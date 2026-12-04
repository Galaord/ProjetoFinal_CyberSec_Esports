"""M21 — nikto."""

import shutil

from lib import common

META = {"id": "M21"}


def run(ctx):
    if not shutil.which("nikto"):
        return common.resultado("nikto ausente", [common.achado(
            "info", "nikto não instalado", "apt install nikto", "",
            explorar=[], corrigir="")])

    cmd = ["nikto", "-h", ctx.host, "-p", str(ctx.port), "-nointeractive",
           "-ask", "no", "-nolookup", "-maxtime", "120s", "-Tuning", "123b"]
    ctx.cmd(" ".join(cmd))
    _, out, _ = common.sh(cmd, timeout=180)
    out = str(out or "")

    if "Unable to connect" in out:
        return common.resultado(out, [common.achado(
            "baixo", "nikto não ligou", f"{ctx.host}:{ctx.port} inacessível",
            "Cobertura genérica em falta",
            explorar=[f"nikto -h {ctx.host} -p {ctx.port}"], corrigir="")])

    itens = [l.strip() for l in out.splitlines()
             if l.strip().startswith("+ [") and "Suggested security header" not in l
             and "SilverStream" not in l and "might be interesting" not in l]
    headers = [l.strip() for l in out.splitlines() if "Suggested security header" in l]
    f = []
    if itens:
        f.append(common.achado(
            "medio", f"{len(itens)} observações do nikto", itens[0][:200],
            "Detalhes de configuração do servidor (ver log).",
            explorar=[f"nikto -h {ctx.host} -p {ctx.port} -Tuning 123b"],
            corrigir=""))
    if headers:
        f.append(common.achado(
            "baixo", f"{len(headers)} cabeçalhos de segurança em falta (nikto)",
            ", ".join(h.split("missing:")[1].split(".")[0].strip() for h in headers),
            "Confirma por ferramenta independente o que M05 já aponta.",
            explorar=[], corrigir=""))
    return common.resultado(out, f)