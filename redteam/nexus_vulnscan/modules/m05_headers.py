"""M05 — auditoria de cabeçalhos HTTP de segurança."""

from lib import common

META = {"id": "M05"}

CHECKS = {
    "Strict-Transport-Security": (
        "baixo", "HSTS ausente",
        "Permite downgrade de HTTPS para HTTP.",
        "Adicionar Strict-Transport-Security: max-age=31536000; includeSubDomains."),
    "Content-Security-Policy": (
        "medio", "CSP ausente",
        "Sem defesa em profundidade contra XSS e injecção de scripts.",
        "Definir uma política Content-Security-Policy restritiva."),
    "X-Content-Type-Options": (
        "baixo", "X-Content-Type-Options ausente",
        "Permite MIME sniffing pelo browser.",
        "Adicionar X-Content-Type-Options: nosniff."),
    "Referrer-Policy": (
        "baixo", "Referrer-Policy ausente",
        "Pode vazar URLs internos ou parâmetros sensíveis no cabeçalho Referer.",
        "Adicionar Referrer-Policy: strict-origin-when-cross-origin."),
    "Permissions-Policy": (
        "info", "Permissions-Policy ausente",
        "Não restringe APIs do browser (câmara, microfone, geolocalização).",
        "Adicionar Permissions-Policy restringindo funcionalidades não usadas."),
    "X-Frame-Options": (
        "baixo", "X-Frame-Options ausente",
        "A aplicação pode ser embutida em iframes (clickjacking).",
        "Adicionar X-Frame-Options: DENY ou frame-ancestors na CSP."),
}


def run(ctx):
    r = common.http(ctx.url("/"))
    out = [f"status={r['status']}"]
    for k, v in r["headers"].items():
        out.append(f"  {k}: {v}")

    headers_lower = {k.lower() for k in r["headers"]}
    f = []
    for h, (sev, titulo, impacto, corrigir) in CHECKS.items():
        if h.lower() not in headers_lower:
            f.append(common.achado(
                sev, titulo,
                f"Cabeçalho {h} ausente em GET /",
                impacto,
                explorar=[f"curl -sI {ctx.base_url}/"],
                corrigir=corrigir))

    if not f:
        f.append(common.achado(
            "info", "Cabeçalhos de segurança presentes",
            "Todos os cabeçalhos verificados foram encontrados.",
            "Boa postura base de hardening HTTP.",
            explorar=[], corrigir=""))

    return common.resultado("\n".join(out), f)