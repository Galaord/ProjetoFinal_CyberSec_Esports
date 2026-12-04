"""M14 — painel /admin/."""

from lib import common

META = {"id": "M14"}


def run(ctx):
    out, f = [], []
    r = common.http(ctx.url("/admin/"), follow=False)
    loc = r["headers"].get("Location", "")
    out.append(f"/admin/ -> {r['status']} {loc}")

    rl = common.http(ctx.url("/admin/login/"))
    django = "Django" in rl["body"] or "csrfmiddlewaretoken" in rl["body"]
    out.append(f"/admin/login/ -> {rl['status']} (django={django})")

    if r["status"] in (200, 302) or rl["status"] == 200:
        f.append(common.achado(
            "medio", "Painel de administração exposto",
            f"/admin/ responde {r['status']}; login acessível em /admin/login/",
            "Interface de gestão do Django ao alcance da rede; alvo de brute force "
            "e de exploits de admin.",
            explorar=[f"curl -s {ctx.base_url}/admin/login/ | grep -o 'csrfmiddlewaretoken'",
                      f"hydra -l admin -P rockyou.txt {ctx.host} http-post-form "
                      f"'/admin/login/:username=^USER^&password=^PASS^&csrfmiddlewaretoken=TOK:"
                      f"F=Please enter the correct'"],
            corrigir=""))
    return common.resultado("\n".join(out), f)