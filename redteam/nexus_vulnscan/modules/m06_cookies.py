"""M06 — auditoria de flags de segurança em cookies."""

from lib import common

META = {"id": "M06"}


def _login(ctx, user, pw):
    r = common.post_form(ctx, "/login/", {"nickname": user, "password": pw}, follow=False)
    return any(c.startswith("sessionid") for c in r.get("set_cookie", [])), r


def run(ctx):
    out, f = [], []
    for caminho in ("/", "/login/", "/registo/"):
        r = common.http(ctx.url(caminho))
        for c in r["set_cookie"]:
            out.append(f"{caminho}  {c}")

    csrf = next((c for c in common.http(ctx.url("/login/"))["set_cookie"]
                 if c.startswith("csrftoken")), "")
    if csrf:
        if "secure" not in csrf.lower():
            f.append(common.achado(
                "medio", "Cookie csrftoken sem flag Secure",
                f"Set-Cookie: {csrf.split(';')[0]} (sem Secure)",
                "Em HTTP o token viaja em claro e é legível numa rede partilhada. "
                "HttpOnly no csrftoken é omitido de propósito (o JS usa-o).",
                explorar=[f"tcpdump -i eth0 -A 'tcp port {ctx.port}' | grep -i csrftoken"],
                corrigir="CSRF_COOKIE_SECURE = True (exige HTTPS)."))
        if "samesite" not in csrf.lower():
            f.append(common.achado(
                "baixo", "Cookie csrftoken sem SameSite", csrf.split(";")[0],
                "CSRF cross-site facilitado.",
                explorar=[f"curl -sI {ctx.base_url}/login/ | grep -i set-cookie"],
                corrigir="CSRF_COOKIE_SAMESITE = 'Lax'"))

    creds = ctx.state.get("creds") or ("admin", "password")
    ok, r_login = _login(ctx, *creds)
    out.append(f"login {creds[0]}:{creds[1]} -> {'sessão criada' if ok else 'sem sessão'}")
    if ok:
        s = next((c for c in r_login.get("set_cookie", []) if c.startswith("sessionid")), "")
        out.append(f"[sessão] sessionid: {s.split(';')[0] if s else '?'}")
        if s and "httponly" not in s.lower():
            f.append(common.achado(
                "alto", "Cookie sessionid sem HttpOnly", s.split(";")[0],
                "Permite roubo de sessão via XSS (document.cookie).",
                explorar=[f"curl -sI {ctx.base_url}/login/ | grep -i sessionid"],
                corrigir="SESSION_COOKIE_HTTPONLY = True."))
        if s and "secure" not in s.lower():
            f.append(common.achado(
                "alto", "Cookie sessionid sem flag Secure", "sessionid em HTTP",
                "Sniffing da rede entrega a conta autenticada sem brute force.",
                explorar=[f"tcpdump -i eth0 -A 'tcp port {ctx.port}' | grep -i sessionid"],
                corrigir="SESSION_COOKIE_SECURE = True + HTTPS."))
    else:
        f.append(common.achado(
            "info", "Sem sessão para avaliar flags do sessionid",
            f"login {creds[0]} falhou; ver M17",
            "Cobertura parcial nesta ronda.", explorar=["correr M17 primeiro"], corrigir=""))

    if not f:
        f.append(common.achado("info", "Sem falhas nas flags de cookies",
                               "Cookies analisados sem flags em falta",
                               "Boa configuração base.", explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)