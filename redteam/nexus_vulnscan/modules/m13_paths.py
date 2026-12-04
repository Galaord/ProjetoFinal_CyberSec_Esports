"""M13 — descoberta de caminhos Django."""

import os
import queue
import threading

from lib import common

META = {"id": "M13"}
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUIDO = {"logout", "admin/logout"}


def run(ctx):
    with open(os.path.join(BASE, "wordlists", "django_paths.txt"), encoding="utf-8") as fh:
        palavras = [l.strip() for l in fh if l.strip()]

    fila, achados, lock = queue.Queue(), [], threading.Lock()
    for p in palavras:
        fila.put(p)

    def worker():
        while True:
            try:
                p = fila.get_nowait()
            except queue.Empty:
                return
            r = common.http(ctx.url(p))
            if r["status"] in (200, 401, 403):
                with lock:
                    achados.append((r["status"], p.strip("/"), len(r["body"])))
            fila.task_done()

    ts = [threading.Thread(target=worker, daemon=True) for _ in range(12)]
    [t.start() for t in ts]
    [t.join(timeout=150) for t in ts]

    achados.sort()
    out = [f"{s} {n:7}B /{p}" for s, p, n in achados]
    f = []
    publicos = [p for s, p, n in achados if s == 200 and p and p not in RUIDO]
    if publicos:
        f.append(common.achado(
            "medio", "Endpoints acessíveis sem sessão",
            ", ".join("/" + p for p in publicos),
            "Cada endpoint é superfície de ataque; /teste/ e /comunidade/ "
            "entregam dados de BD sem login.",
            explorar=[f"curl -s {ctx.base_url}/{p}" for p in publicos[:3]],
            corrigir="Rever o que deve ser público e aplicar @login_required."))
    if not achados:
        f.append(common.achado("info", "Sem caminhos extra", "só as rotas conhecidas",
                               "", explorar=[], corrigir=""))
    return common.resultado("\n".join(out), f)