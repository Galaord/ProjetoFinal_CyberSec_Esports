"""M22 — relatório consolidado (HTML interativo, Markdown e resumo TXT)."""

import csv
import html
import os
import re
from datetime import datetime

from lib import common

META = {"id": "M22"}

PESO = {"crit": 25, "alto": 10, "medio": 4, "baixo": 1, "info": 0}
ORDEM = ["crit", "alto", "medio", "baixo", "info"]
LABEL = {
    "crit": "Crítico",
    "alto": "Alto",
    "medio": "Médio",
    "baixo": "Baixo",
    "info": "Info",
}


def _chave(t):
    return re.sub(r"[^a-zà-ú ]+", " ", (t or "").lower()).strip()


def _dedup(linhas):
    vistos, saida = set(), []
    for l in linhas:
        k = (l.get("modulo"), _chave(l.get("titulo")))
        if k in vistos:
            continue
        vistos.add(k)
        saida.append(l)
    return saida


def run(ctx):
    csv_path = os.path.join(ctx.sess_dir, "resultados.csv")
    with open(csv_path, newline="", encoding="utf-8") as fh:
        linhas = _dedup([l for l in csv.DictReader(fh) if l.get("modulo") != "M22"])

    contagem = {s: sum(1 for l in linhas if l.get("severidade") == s) for s in ORDEM}
    graves = [l for l in linhas if l.get("severidade") != "info"]
    score = min(100, sum(PESO.get(l.get("severidade"), 0) for l in graves))
    banda = (
        "CRÍTICO" if score >= 60 else
        "ALTO" if score >= 35 else
        "MÉDIO" if score >= 15 else
        "BAIXO"
    )
    cor_banda = (
        "#ef4444" if score >= 60 else
        "#f97316" if score >= 35 else
        "#eab308" if score >= 15 else
        "#22c55e"
    )
    data_rel = datetime.now().strftime("%Y-%m-%d %H:%M")

    # ------------------------------------------------------------------
    # 1. Markdown (relatorio.md)
    # ------------------------------------------------------------------
    md = [
        f"# Relatório de Auditoria — NEXUS ARENA",
        "",
        f"- **Alvo:** `{ctx.base_url}`",
        f"- **Data:** {data_rel}",
        f"- **Índice de Risco:** **{score}/100 ({banda})**",
        f"- **Sessão:** `{os.path.basename(ctx.sess_dir)}`",
        "",
        "## Resumo por Severidade",
        "",
        "| Severidade | Quantidade |",
        "| :--- | :---: |",
    ]
    for s in ORDEM:
        md.append(f"| {LABEL[s]} | {contagem[s]} |")
    md.append("")

    plano = []
    for sev in ORDEM:
        grupo = [l for l in linhas if l.get("severidade") == sev]
        if not grupo:
            continue
        md += [f"## {LABEL[sev].upper()} ({len(grupo)})", ""]
        for l in grupo:
            md += [
                f"### {l['modulo']} — {l['titulo']}",
                f"- **Evidência:** {l['evidencia'] or '-'}",
                f"- **Impacto:** {l['impacto'] or '-'}",
            ]
            if l.get("exploracao"):
                md.append("- **Referência / Verificação:**")
                for e in l["exploracao"].split(" ; "):
                    if e.strip():
                        md += ["  ```", f"  {e.strip()}", "  ```"]
            if l.get("correcao"):
                md.append(f"- **Recomendação:** {l['correcao']}")
            md.append("")
            if sev in ("crit", "alto") and l.get("correcao"):
                plano.append(f"{len(plano) + 1}. [{sev.upper()}] {l['modulo']} — {l['titulo']}")

    if plano:
        md += ["## Prioridades de Remediação", ""] + plano + [""]

    md_path = os.path.join(ctx.sess_dir, "relatorio.md")
    with open(md_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(md))

    # ------------------------------------------------------------------
    # 2. HTML Interativo (relatorio.html)
    # ------------------------------------------------------------------
    cards_html = []
    for sev in ORDEM:
        for l in [x for x in linhas if x.get("severidade") == sev]:
            evid = html.escape(l.get("evidencia") or "-")
            imp = html.escape(l.get("impacto") or "-")
            corr = html.escape(l.get("correcao") or "-")
            exp = html.escape(l.get("exploracao") or "")
            mod = html.escape(l.get("modulo") or "")
            tit = html.escape(l.get("titulo") or "")
            bloco_exp = (
                f"<details><summary>Ver referência técnica</summary>"
                f"<pre>{exp}</pre></details>"
                if exp.strip() else ""
            )
            cards_html.append(f"""
            <article class="card {sev}" data-sev="{sev}" data-text="{(mod + ' ' + tit + ' ' + evid).lower()}">
              <div class="card-head">
                <span class="pill {sev}">{LABEL[sev].upper()}</span>
                <span class="mod">{mod}</span>
                <h3>{tit}</h3>
              </div>
              <div class="grid-info">
                <div><strong>Evidência</strong><p>{evid}</p></div>
                <div><strong>Impacto</strong><p>{imp}</p></div>
              </div>
              <div class="fix"><strong>Recomendação:</strong> {corr}</div>
              {bloco_exp}
            </article>""")

    doc = f"""<!doctype html>
<html lang="pt">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Relatório NEXUS ARENA — {html.escape(ctx.base_url)}</title>
<style>
  :root {{
    --bg: #0b1120; --surface: #111827; --surface2: #1e293b;
    --text: #f1f5f9; --muted: #94a3b8; --border: #334155;
    --crit: #ef4444; --alto: #f97316; --medio: #eab308; --baixo: #38bdf8; --info: #64748b;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
    background: var(--bg); color: var(--text);
    margin: 0; padding: 32px 20px; line-height: 1.5;
  }}
  .wrap {{ max-width: 1020px; margin: 0 auto; }}
  header {{
    background: var(--surface); border: 1px solid var(--border);
    border-radius: 14px; padding: 24px 28px; margin-bottom: 20px;
    display: flex; flex-wrap: wrap; justify-content: space-between; gap: 20px; align-items: center;
  }}
  h1 {{ margin: 0 0 6px; font-size: 24px; letter-spacing: .3px; }}
  .meta {{ color: var(--muted); font-size: 13px; }}
  .meta code {{ color: #e2e8f0; background: var(--surface2); padding: 2px 6px; border-radius: 5px; }}
  .risk-box {{ min-width: 240px; text-align: right; }}
  .risk-num {{ font-size: 28px; font-weight: 800; color: {cor_banda}; }}
  .bar {{ height: 8px; background: var(--surface2); border-radius: 99px; overflow: hidden; margin-top: 8px; }}
  .bar > div {{ height: 100%; width: {score}%; background: {cor_banda}; border-radius: 99px; }}
  .kpis {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
    gap: 12px; margin-bottom: 20px;
  }}
  .kpi {{
    background: var(--surface); border: 1px solid var(--border);
    border-top: 3px solid var(--border); border-radius: 10px; padding: 14px 16px;
  }}
  .kpi.crit {{ border-top-color: var(--crit); }}
  .kpi.alto {{ border-top-color: var(--alto); }}
  .kpi.medio {{ border-top-color: var(--medio); }}
  .kpi.baixo {{ border-top-color: var(--baixo); }}
  .kpi.info {{ border-top-color: var(--info); }}
  .kpi .n {{ font-size: 26px; font-weight: 800; }}
  .kpi .l {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: .8px; }}
  .toolbar {{
    display: flex; flex-wrap: wrap; gap: 8px; align-items: center;
    justify-content: space-between; margin-bottom: 18px;
  }}
  .filters {{ display: flex; flex-wrap: wrap; gap: 6px; }}
  button.flt {{
    background: var(--surface); color: var(--text); border: 1px solid var(--border);
    padding: 6px 12px; border-radius: 8px; cursor: pointer; font-size: 13px;
  }}
  button.flt.active {{ background: #2563eb; border-color: #2563eb; }}
  input.search {{
    background: var(--surface); color: var(--text); border: 1px solid var(--border);
    padding: 7px 12px; border-radius: 8px; min-width: 240px; font-size: 13px;
  }}
  .card {{
    background: var(--surface); border: 1px solid var(--border);
    border-left: 5px solid var(--info); border-radius: 10px;
    padding: 16px 20px; margin-bottom: 12px;
  }}
  .card.crit {{ border-left-color: var(--crit); }}
  .card.alto {{ border-left-color: var(--alto); }}
  .card.medio {{ border-left-color: var(--medio); }}
  .card.baixo {{ border-left-color: var(--baixo); }}
  .card-head {{ display: flex; flex-wrap: wrap; align-items: center; gap: 10px; margin-bottom: 10px; }}
  .card-head h3 {{ margin: 0; font-size: 16px; }}
  .pill {{
    font-size: 11px; font-weight: 700; padding: 3px 8px; border-radius: 99px;
    letter-spacing: .6px; background: var(--surface2);
  }}
  .pill.crit {{ background: rgba(239,68,68,.2); color: #fca5a5; }}
  .pill.alto {{ background: rgba(249,115,22,.2); color: #fdba74; }}
  .pill.medio {{ background: rgba(234,179,8,.2); color: #fde047; }}
  .pill.baixo {{ background: rgba(56,189,248,.2); color: #7dd3fc; }}
  .pill.info {{ background: rgba(100,116,139,.25); color: #cbd5e1; }}
  .mod {{
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 12px; color: var(--muted); background: var(--surface2);
    padding: 2px 7px; border-radius: 6px;
  }}
  .grid-info {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 12px; }}
  .grid-info strong {{ font-size: 12px; color: var(--muted); text-transform: uppercase; }}
  .grid-info p {{ margin: 4px 0 0; font-size: 14px; }}
  .fix {{
    margin-top: 12px; padding: 10px 12px; background: rgba(34,197,94,.08);
    border: 1px solid rgba(34,197,94,.25); border-radius: 8px; font-size: 14px;
  }}
  details {{ margin-top: 10px; }}
  summary {{ cursor: pointer; font-size: 12px; color: var(--muted); }}
  pre {{
    background: #020617; color: #cbd5e1; padding: 10px 12px; border-radius: 8px;
    overflow-x: auto; font-size: 12px; margin: 8px 0 0;
  }}
  @media print {{
    body {{ background: #fff; color: #111; padding: 0; }}
    header, .kpi, .card {{ background: #fff; border-color: #cbd5e1; break-inside: avoid; }}
    .toolbar {{ display: none; }}
    pre {{ background: #f8fafc; color: #0f172a; border: 1px solid #cbd5e1; }}
  }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <div>
      <h1>Auditoria NEXUS ARENA</h1>
      <div class="meta">
        Alvo: <code>{html.escape(ctx.base_url)}</code> &nbsp;•&nbsp;
        Data: {data_rel} &nbsp;•&nbsp;
        Total de achados: <strong>{len(linhas)}</strong>
      </div>
    </div>
    <div class="risk-box">
      <div class="risk-num">{score}/100 — {banda}</div>
      <div class="bar"><div></div></div>
    </div>
  </header>

  <section class="kpis">
    <div class="kpi crit"><div class="n">{contagem['crit']}</div><div class="l">Crítico</div></div>
    <div class="kpi alto"><div class="n">{contagem['alto']}</div><div class="l">Alto</div></div>
    <div class="kpi medio"><div class="n">{contagem['medio']}</div><div class="l">Médio</div></div>
    <div class="kpi baixo"><div class="n">{contagem['baixo']}</div><div class="l">Baixo</div></div>
    <div class="kpi info"><div class="n">{contagem['info']}</div><div class="l">Info</div></div>
  </section>

  <div class="toolbar">
    <div class="filters">
      <button class="flt active" onclick="filtrar('all', this)">Todos ({len(linhas)})</button>
      <button class="flt" onclick="filtrar('crit', this)">Crítico ({contagem['crit']})</button>
      <button class="flt" onclick="filtrar('alto', this)">Alto ({contagem['alto']})</button>
      <button class="flt" onclick="filtrar('medio', this)">Médio ({contagem['medio']})</button>
      <button class="flt" onclick="filtrar('baixo', this)">Baixo ({contagem['baixo']})</button>
      <button class="flt" onclick="filtrar('info', this)">Info ({contagem['info']})</button>
    </div>
    <input class="search" type="search" placeholder="Pesquisar módulo ou título..." oninput="pesquisar(this.value)">
  </div>

  <main id="lista">
    {''.join(cards_html) or '<p class="meta">Sem achados registados nesta sessão.</p>'}
  </main>
</div>

<script>
let sevAtual = 'all';
let textoAtual = '';
function aplicar() {{
  document.querySelectorAll('.card').forEach(c => {{
    const okSev = (sevAtual === 'all' || c.dataset.sev === sevAtual);
    const okTxt = (!textoAtual || c.dataset.text.includes(textoAtual));
    c.style.display = (okSev && okTxt) ? '' : 'none';
  }});
}}
function filtrar(sev, btn) {{
  sevAtual = sev;
  document.querySelectorAll('.flt').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  aplicar();
}}
function pesquisar(v) {{
  textoAtual = (v || '').toLowerCase().trim();
  aplicar();
}}
</script>
</body>
</html>"""

    html_path = os.path.join(ctx.sess_dir, "relatorio.html")
    with open(html_path, "w", encoding="utf-8") as fh:
        fh.write(doc)

    txt_path = os.path.join(ctx.sess_dir, "resumo.txt")
    with open(txt_path, "w", encoding="utf-8") as fh:
        fh.write("\n".join([f"Risco: {score}/100 ({banda})"] + plano))

    return common.resultado(
        "\n".join(md[:45]),
        [common.achado(
            "info",
            f"Relatório gerado — risco {score}/100 ({banda})",
            f"{len(graves)} achados com severidade + {len(linhas) - len(graves)} informativos",
            "Relatório disponível em HTML, Markdown e TXT.",
            explorar=[html_path],
            corrigir="",
        )],
    )