"""M08 — clickjacking."""

from lib import common

META = {"id": "M08"}


def run(ctx):
    r = common.http(ctx.url("/"))
    xfo = r["headers"].get("X-Frame-Options", "")
    csp = r["headers"].get("Content-Security-Policy", "")
    out = [f"X-Frame-Options: {xfo or '(ausente)'}",
           f"CSP frame-ancestors: {'sim' if 'frame-ancestors' in csp else 'não'}"]

    f = []
    if xfo.upper() in ("DENY", "SAMEORIGIN") or "frame-ancestors" in csp:
        f.append(common.achado(
            "info", "Clickjacking mitigado",
            f"X-Frame-Options: {xfo or '(ausente)'}" + ("" if xfo else " + CSP frame-ancestors"),
            "A aplicação não pode ser embebida em iframes de terceiros.",
            explorar=[], corrigir=""))
    else:
        f.append(common.achado(
            "baixo", "Sem protecção anti-clickjacking",
            "X-Frame-Options e CSP frame-ancestors ausentes",
            "Botões podem ser sobrepostos num iframe controlado pelo atacante.",
            explorar=[f"curl -sI {ctx.base_url}/"],
            corrigir="X_FRAME_OPTIONS = 'DENY' ou CSP frame-ancestors 'none'"))
    return common.resultado("\n".join(out), f)