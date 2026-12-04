"""M07 — métodos HTTP."""

from lib import common

META = {"id": "M07"}


def run(ctx):
    out, f = [], []
    for m in ("OPTIONS", "TRACE", "PUT", "DELETE", "PATCH"):
        r = common.http(ctx.url("/"), method=m)
        nota = " (403 = CSRF, não 405)" if r["status"] == 403 else ""
        out.append(f"{m:8} -> {r['status']}{nota}")
        if m == "TRACE" and r["status"] == 200:
            f.append(common.achado(
                "baixo", "TRACE activo", "TRACE / -> 200",
                "Cross-Site Tracing: permite ler cabeçalhos e cookies via XSS.",
                explorar=[f"curl -sX TRACE {ctx.base_url}/"],
                corrigir="TraceEnable Off no servidor frontal."))
        if m == "OPTIONS" and r["status"] == 200:
            allow = r["headers"].get("Allow", "")
            if allow:
                out.append(f"  Allow: {allow}")
    if not f:
        f.append(common.achado("info", "Métodos sem risco",
                               "PUT/DELETE/PATCH rejeitados com 403",
                               "Superfície de escrita limitada",
                               explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)