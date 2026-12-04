"""M04 — verificação de HTTPS, redirect e certificado."""

from lib import common

META = {"id": "M04"}


def run(ctx):
    out, f = [], []
    tls_ativo = False

    for porta in (443, 8443):
        if common.tcp_open(ctx.host, porta):
            tls_ativo = True
            cmd = ["openssl", "s_client", "-connect", f"{ctx.host}:{porta}",
                   "-servername", ctx.host]
            ctx.cmd(" ".join(cmd))
            _, o, _ = common.sh(cmd, timeout=20)
            out.append(o[:4000])
            f.append(common.achado(
                "info", f"TLS aberto na porta {porta}",
                f"{ctx.host}:{porta} aceita ligações TLS",
                "Serviço HTTPS disponível para validação de certificado e cifras.",
                explorar=[f"openssl s_client -connect {ctx.host}:{porta}"], corrigir=""))

    if not tls_ativo:
        f.append(common.achado(
            "medio", "Sem serviço HTTPS nas portas 443/8443",
            "Portas 443 e 8443 fechadas",
            "Todo o tráfego (credenciais e cookies incluídos) circula em texto limpo.",
            explorar=[f"nc -zv {ctx.host} 443 8443"],
            corrigir="Terminar TLS num proxy reverso com certificado válido."))
        return common.resultado("\n".join(out), f)

    r = common.http(ctx.url("/"), follow=False)
    loc = r["headers"].get("Location", "")
    out.append(f"[GET / sem seguir] status={r['status']} Location={loc}")
    if r["status"] not in (301, 302, 308):
        f.append(common.achado(
            "baixo", "Sem redirect automático para HTTPS",
            f"GET / devolveu HTTP {r['status']}",
            "Quem aceda por HTTP permanece em canal não cifrado.",
            explorar=[f"curl -sI {ctx.base_url}/"],
            corrigir="Forçar redirect 301 de HTTP para HTTPS."))
    elif loc.startswith("http://"):
        f.append(common.achado(
            "baixo", "Redirect fraco mantém HTTP", f"Location: {loc}",
            "O redireccionamento não promove para HTTPS.",
            explorar=[f"curl -sI {ctx.base_url}/"],
            corrigir="Alterar o destino do redirect para https://."))
    return common.resultado("\n".join(out), f)