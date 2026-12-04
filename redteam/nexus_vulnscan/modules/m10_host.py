"""M10 — Host header, DEBUG e SECRET_KEY."""

import re

from lib import common

META = {"id": "M10"}


def run(ctx):
    out, f = [], []
    r = common.http(ctx.url("/"), host_header="evil.attacker.com", follow=False)
    out.append(f"Host: evil.attacker.com -> {r['status']}")

    if r["status"] == 400:
        pagina = r["body"]
        ctx.evidencia("M10_disallowedhost.html", pagina)
        out.append("página de debug guardada em evidencias/M10_disallowedhost.html")

        m = re.search(r"SECRET_KEY\s*[=:]\s*['\"]?([\w\-+#!^()@$%&*=.]{30,})", pagina)
        if m:
            chave = m.group(1)
            out.append(f"SECRET_KEY EXTRAÍDA: {chave}")
            f.append(common.achado(
                "alto", "SECRET_KEY exposta numa página de erro",
                f"SECRET_KEY = {chave[:18]}… ({len(chave)} chars)",
                "Com a chave e DEBUG=True forjam-se tokens assinados: reset de password, "
                "signed cookies e mensagens.",
                explorar=[f"curl -s -H 'Host: evil.attacker.com' {ctx.base_url}/ | grep -o 'SECRET_KEY[^<]*'",
                          "python3 -c \"from django.core import signing; print(signing.dumps({'uid':1}, key='CHAVE'))\""],
                corrigir="DEBUG=False e SECRET_KEY em variável de ambiente."))

        if "DEBUG = True" in pagina or ("DEBUG" in pagina and "True" in pagina):
            f.append(common.achado(
                "alto", "DEBUG=True em produção",
                "Página 400 expõe settings, ALLOWED_HOSTS e traceback",
                "Cada erro entrega caminhos internos, SQL e variáveis locais.",
                explorar=[f"curl -s -H 'Host: x.tld' {ctx.base_url}/ | head -50"],
                corrigir="DEBUG = False; servir erros estáticos."))
    else:
        f.append(common.achado("info", "Host header validado",
                               f"host desconhecido -> {r['status']}", "Sem host injection",
                               explorar=[], corrigir=""))

    r2 = common.http(ctx.url("/"), extra_headers={"X-Forwarded-Host": "evil.attacker.com"})
    out.append(f"X-Forwarded-Host -> {r2['status']}")
    if r2["status"] == 200:
        f.append(common.achado(
            "baixo", "X-Forwarded-Host aceite", "cabeçalho aceite sem validação",
            "Com cache/CDN à frente permite envenenar links absolutos.",
            explorar=[f"curl -s -H 'X-Forwarded-Host: evil.attacker.com' {ctx.base_url}/ | head -20"],
            corrigir="USE_X_FORWARDED_HOST = True só atrás de proxy de confiança."))
    return common.resultado("\n".join(out), f)