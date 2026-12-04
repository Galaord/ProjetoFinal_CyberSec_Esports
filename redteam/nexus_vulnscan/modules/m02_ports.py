"""M02 — portas abertas, serviços e versões (nmap)."""

import re

from lib import common, config

META = {"id": "M02"}


def run(ctx):
    out, f = [], []
    cmd = ["nmap", "-sT", "-Pn", "-n", "-p", config.PORTS_TOP, "--open",
           "-sV", "--version-light", "-T4", "--host-timeout", "240s", ctx.host]
    ctx.cmd(" ".join(cmd))
    _, o, _ = common.sh(cmd, timeout=300)
    o = "\n".join(l for l in str(o).splitlines() if not l.startswith("SF:"))
    out.append(o)

    abertas = sorted({m.group(1) for m in re.finditer(r"^(\d+)/tcp\s+open", o, re.M)},
                     key=int)
    out.append(f"\nportas abertas: {abertas}")

    if "3306" in abertas:
        f.append(common.achado(
            "alto", "MySQL/MariaDB exposto à rede",
            f"3306/tcp aberto; versão {re.search(r'mysql\s+(.+)', o).group(1) if re.search(r'mysql\s+(.+)', o) else '?'}",
            "Superfície de ataque directa à base de dados; se a autenticação ceder, "
            "dá acesso a todas as tabelas (incluindo passwords em texto limpo).",
            explorar=[f"mysql -h {ctx.host} -u root --connect-timeout=5"],
            corrigir="Ligar o MariaDB a 127.0.0.1 no my.ini ou filtrar 3306 por ACL."))

    xampp = [p for p in ("80", "8080") if p in abertas]
    if xampp:
        f.append(common.achado(
            "medio", f"Stack XAMPP exposta ({', '.join(xampp)})",
            "Apache/PHP a servir fora da aplicação Django",
            "Acesso directo ao Apache/PHP: painel XAMPP, phpMyAdmin e htdocs.",
            explorar=[f"curl -s http://{ctx.host}:{p}/dashboard/" for p in xampp],
            corrigir="Publicar só a porta da aplicação e restringir com Require ip."))

    if "8000" in abertas:
        f.append(common.achado(
            "medio", "Django em runserver",
            "8000/tcp com WSGIServer CPython (servidor de desenvolvimento)",
            "runserver é mono-processo, sem hardening de estáticos e recarrega com o código.",
            explorar=[f"curl -sI {ctx.base_url}/"],
            corrigir="Passar a gunicorn/waitress atrás de IIS ou nginx."))

    if not f:
        f.append(common.achado("info", "Sem serviços de risco", str(abertas),
                               "Superfície reduzida.", explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)