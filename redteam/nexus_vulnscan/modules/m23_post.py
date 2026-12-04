"""M23 — pós-exploração com credenciais."""

from lib import common

META = {"id": "M23"}


def _login(ctx, user, pw):
    r = common.post_form(ctx, "/login/", {"nickname": user, "password": pw}, follow=False)
    return any(c.startswith("sessionid") for c in r.get("set_cookie", [])), r


def run(ctx):
    out, f = [], []
    creds = ctx.state.get("creds")
    if not creds:
        ok, _ = _login(ctx, "admin", "password")
        creds = ("admin", "password") if ok else None

    if not creds:
        return common.resultado("sem credenciais (corre M17)", [common.achado(
            "info", "Sem credenciais para pós-exploração",
            "M17 não encontrou nada", "Cobertura autenticada em falta.",
            explorar=["correr M17 com lista maior"], corrigir="")])

    user, pw = creds
    ok, r = _login(ctx, user, pw)
    out.append(f"login {user}:{pw} -> {'OK' if ok else 'falhou'}")
    if not ok:
        f.append(common.achado(
            "medio", "Credencial não aceite no login",
            f"{user}:{pw[:40]} recusada em POST /login/",
            "A credencial existe na BD mas o formulário não a valida; ou o campo "
            "não é o esperado, ou a password não é a coluna usada.",
            explorar=[f"curl -c j -s {ctx.base_url}/login/ >/dev/null",
                      f"curl -b j -X POST {ctx.base_url}/login/ -d 'nickname={user}&password=...'"],
            corrigir=""))
        return common.resultado("\n".join(out), f)

    sid = next((c for c in r.get("set_cookie", []) if c.startswith("sessionid")), None)
    if sid:
        out.append("sessionid obtido: " + sid.split(";")[0])
        f.append(common.achado(
            "alto", "Sessão capturada em texto limpo", sid.split(";")[0] + " (reutilizável com curl -b)",
            "Quem observar a rede reutiliza a conta sem saber a password.",
            explorar=[f"curl -b 'sessionid=VALOR' {ctx.base_url}/teste/"],
            corrigir="SESSION_COOKIE_SECURE + HTTPS."))

    for caminho, nome in (("/teste/", "dados internos"), ("/comunidade/", "listagem")):
        rr = common.http(ctx.url(caminho))
        out.append(f"{caminho} autenticado -> {rr['status']} ({len(rr['body'])}B)")
        if rr["status"] == 200:
            f.append(common.achado("info", f"Acesso autenticado a {nome}",
                                   f"{caminho} devolve 200 com sessão",
                                   "Área autenticada alcançada.",
                                   explorar=[f"curl -b 'sessionid=VALOR' {ctx.base_url}{caminho}"],
                                   corrigir=""))

    rr = common.http(ctx.url("/logout/"))
    out.append(f"/logout/ -> {rr['status']}")
    return common.resultado("\n".join(out), f)