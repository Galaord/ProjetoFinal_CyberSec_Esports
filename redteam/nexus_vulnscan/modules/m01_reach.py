"""M01 — alcance do host, ICMP e tabela de rota."""

from lib import common

META = {"id": "M01"}


def run(ctx):
    out, f = [], []
    ctx.cmd(f"ping -c 3 {ctx.host}")
    rc, o, _ = common.sh(["ping", "-c", "3", "-W", "2", ctx.host], timeout=20)
    out.append(o)

    if rc == 0:
        f.append(common.achado(
            "info", "Host responde a ICMP",
            f"ping -c 3 {ctx.host} devolveu rc=0",
            "Confirma conectividade L3 directa com o alvo.",
            explorar=[f"ping -c 3 {ctx.host}"],
            corrigir=""))
        _, o2, _ = common.sh(["ping", "-c", "1", "-W", "2", ctx.host], timeout=8)
        out.append(o2)
    else:
        f.append(common.achado(
            "info", "Sem resposta ICMP",
            f"ping -c 3 {ctx.host} devolveu rc={rc}",
            "ICMP pode estar filtrado por firewall; usar sondas TCP nos módulos seguintes.",
            explorar=[f"nmap -Pn -sn {ctx.host}"],
            corrigir=""))

    _, o3, _ = common.sh(["ip", "route", "get", ctx.host], timeout=8)
    out.append("\n[rota]\n" + o3)
    return common.resultado("\n".join(out), f)