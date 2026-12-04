"""M24 — versões e fim de suporte."""

from lib import common, config

META = {"id": "M24"}


def run(ctx):
    out, f = [], []
    servidores = {}

    for porta in config.XAMPP_PORTS:
        r = common.http(f"http://{ctx.target}:{porta}/", host_header=None, follow=False)
        srv = r["headers"].get("Server", "")
        if srv:
            servidores.setdefault(srv, []).append(str(porta))
            out.append(f"porta {porta}: {srv}")

    app = common.http(ctx.url("/"))["headers"].get("Server", "")
    out.append("aplicação: " + app)

    for chave, motivo in config.EOL.items():
        if chave.startswith("WSGIServer"):
            f.append(common.achado(
                "medio", "Django em servidor de desenvolvimento",
                f"{motivo} — {app[:80]}",
                "runserver é mono-processo, sem hardening e recarrega com o código.",
                explorar=["python3 nexus_menu.py --alvo %s:%d --mods M02" % (ctx.host, ctx.port)],
                corrigir=""))
            continue
        for srv, portas in servidores.items():
            if chave.split()[0].lower() in srv.lower():
                f.append(common.achado(
                    "medio", f"{chave} fora de suporte",
                    f"{motivo} — portas {', '.join(portas)}: {srv[:80]}",
                    "Sem patches novos; CVEs recentes ficam abertos.",
                    explorar=[f"searchsploit '{chave}'",
                              f"nmap -p {','.join(portas)} -sV --script http-vuln* {ctx.target}"],
                    corrigir=""))
    if not f:
        f.append(common.achado("info", "Versões sem EOL conhecido", str(servidores),
                               "", explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)