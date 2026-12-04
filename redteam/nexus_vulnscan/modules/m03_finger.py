"""M03 — fingerprint da aplicação web."""

import re
from lib import common

META = {"id": "M03"}


def run(ctx):
    out, f = [], []
    ctx.cmd(f"whatweb {ctx.base_url}")
    _, o, _ = common.sh(["whatweb", "--color=never", "-a", "3", ctx.base_url], timeout=90)
    out.append(o)

    r = common.http(ctx.url("/"))
    out.append(f"\n[GET /] status={r['status']}")
    for k, v in r["headers"].items():
        out.append(f"  {k}: {v}")

    srv = r["headers"].get("Server", "")
    if srv:
        f.append(common.achado(
            "baixo", f"Divulgação de banner Server: {srv}",
            f"Server: {srv}",
            "Facilita identificação de versão e procura de CVEs conhecidos.",
            explorar=[f"curl -sI {ctx.base_url}/"],
            corrigir="Ocultar ou minimizar o cabeçalho Server no proxy reverso."))

    if "DisallowedHost" in r["body"]:
        f.append(common.achado(
            "baixo", "400 DisallowedHost exposto",
            "Resposta contém excepção DisallowedHost do Django",
            "Confirma stack Django e revela restrição de ALLOWED_HOSTS (usar Host: localhost).",
            explorar=[f"curl -s -H 'Host: localhost' {ctx.base_url}/"],
            corrigir="Desactivar DEBUG=True e configurar páginas de erro 400 genéricas."))

    if re.search(r"Django", " ".join(r["headers"].values()) + r["body"][:4000], re.I):
        f.append(common.achado(
            "info", "Stack Django confirmada",
            "Assinatura Django detectada nos cabeçalhos ou corpo HTTP",
            "Permite focar testes em rotas e misconfigurações específicas de Django.",
            explorar=[f"whatweb -a 3 {ctx.base_url}"],
            corrigir=""))

    if not f:
        f.append(common.achado(
            "info", "Sem assinaturas óbvias detectadas",
            f"HTTP {r['status']}", "Fingerprint inconclusivo.",
            explorar=[], corrigir=""))

    return common.resultado("\n".join(out), f)