"""M16 — enumeração de contas."""

import random

from lib import common

META = {"id": "M16"}


def _login(ctx, user, pw):
    r = common.post_form(ctx, "/login/", {"nickname": user, "password": pw}, follow=False)
    return any(c.startswith("sessionid") for c in r.get("set_cookie", []))


def _probe(ctx, nick):
    pw = "Nx%06d" % random.randint(100000, 999999)
    common.post_form(ctx, "/registo/",
                     {"nickname": nick, "email": f"{nick}{random.randint(1,9999)}@audit.pt",
                      "password": pw}, follow=False)
    return not _login(ctx, nick, pw)


def run(ctx):
    out, f = [], []
    admin = _probe(ctx, "admin")
    livre = "probe%d" % random.randint(100000, 999999)
    novo = _probe(ctx, livre)
    out += [f"'admin' existe -> {admin}", f"'{livre}' (novo) existe -> {novo}"]

    if admin and not novo:
        f.append(common.achado(
            "medio", "Enumeração de contas por nickname",
            f"admin=True, {livre}=False — oráculo registo+login por sessionid",
            "Confirma contas existentes antes de atacar a password; nicknames "
            "válidos colhem-se em /comunidade/.",
            explorar=[f"curl -s -X POST {ctx.base_url}/registo/ "
                      f"-d 'nickname=admin&email=x@x.pt&password=Nx1'",
                      f"curl -c j -X POST {ctx.base_url}/login/ -d 'nickname=admin&password=Nx1'",
                      "# sessionid presente = conta nova; ausente = já existia"],
            corrigir=""))
    elif admin and novo:
        f.append(common.achado(
            "baixo", "Enumeração inconclusiva — login não confirma",
            f"admin={admin}, {livre}={novo}: ambos deram 'existe'",
            "O oráculo registo+login não está a autenticar; sem credenciais "
            "válidas o M16 não distingue os casos.",
            explorar=["correr M19 e reutilizar uma credencial em M17"], corrigir=""))
    else:
        f.append(common.achado(
            "info", "Sem enumeração por nickname", f"admin={admin}, {livre}={novo}",
            "", explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)