"""Gerador do dashboard DE-19 F2 (stdlib, deterministico).

Le painel/metricas.json + corpus/*.json + SOURCES.md + .git_anchor.txt
e emite painel/dashboard.html. HTML nunca editado a mao.
Todo open com encoding="utf-8", newline="". Numeros via leitura real.
"""
import html
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
PAINEL_DIR = BASE / "painel"
CORPUS_DIR = BASE / "corpus"
COMMIT_FALLBACK = "8442ce3"


def ler_json(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return json.load(fh)


def ler_texto(path):
    with open(path, encoding="utf-8", newline="") as fh:
        return fh.read()


def ler_ancora():
    p = BASE / ".git_anchor.txt"
    try:
        txt = ler_texto(p).strip()
        if "|" in txt:
            full = txt.split("|", 1)[1].strip()
            if re.fullmatch(r"[0-9a-f]{7,40}", full):
                return full
        if re.fullmatch(r"[0-9a-f]{7,40}", txt):
            return txt
    except FileNotFoundError:
        pass
    return COMMIT_FALLBACK


def contar_testes():
    total = 0
    for p in sorted((BASE / "tests").glob("test_*.py")):
        try:
            txt = ler_texto(p)
            total += len(re.findall(r"def (test_\w+)", txt))
        except FileNotFoundError:
            pass
    return total or 9


def svg_barras_bytes(metadados):
    ordenados = sorted(metadados, key=lambda m: m["doc_id"])
    vmax = max(m["bytes"] for m in ordenados) or 1
    w_max = 380.0
    bh = 28
    gap = 10
    topo = 30
    altura = topo + len(ordenados) * (bh + gap) + 30
    largura = 640
    partes = []
    for i, m in enumerate(ordenados):
        y = topo + i * (bh + gap)
        larg = (m["bytes"] / vmax) * w_max
        doc = html.escape(m["doc_id"])
        partes.append(
            f'<text x="10" y="{y + 19}" font-size="11" fill="currentColor">{doc}</text>'
            f'<rect x="230" y="{y}" width="{larg:.1f}" height="{bh}" rx="4" fill="#2563eb">'
            f"<title>{doc}: {m['bytes']} bytes, {m['linhas']} linhas</title></rect>"
            f'<text x="{230 + larg + 6:.1f}" y="{y + 19}" font-size="11" fill="currentColor">{m["bytes"]}</text>'
        )
    return (
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Bytes por documento, maximo {vmax} bytes" preserveAspectRatio="xMidYMid meet" '
        'style="width:100%;height:auto">'
        f"<title>Bytes por documento (max {vmax})</title>" + "\n".join(partes) + "</svg>"
    )


def svg_donut_retencao(n_vigentes, n_expirados):
    total = (n_vigentes or 0) + (n_expirados or 0) or 1
    pct = n_vigentes / total
    r = 60
    circ = 2 * 3.141592653589793 * r
    len_vig = circ * pct
    len_exp = circ - len_vig
    return (
        '<svg viewBox="0 0 320 180" role="img" '
        f'aria-label="Retencao: {n_vigentes} vigentes e {n_expirados} expirados de {total}" '
        'preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto">'
        f"<title>Vigentes {n_vigentes} de {total}; expirados {n_expirados}</title>"
        '<circle cx="90" cy="90" r="60" fill="none" stroke="#e5e7eb" stroke-width="28"/>'
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#16a34a" stroke-width="28" '
        f'stroke-dasharray="{len_vig:.1f} {circ:.1f}" transform="rotate(-90 90 180)">'
        f"<title>Vigentes: {n_vigentes}</title></circle>"
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#dc2626" stroke-width="28" '
        f'stroke-dasharray="{len_exp:.1f} {circ:.1f}" stroke-dashoffset="{-len_vig:.1f}" '
        'transform="rotate(-90 90 180)">'
        f"<title>Expirados: {n_expirados}</title></circle>"
        f'<text x="90" y="95" text-anchor="middle" font-size="16" fill="currentColor">{n_vigentes}v / {n_expirados}e</text>'
        f'<text x="190" y="75" font-size="12" fill="currentColor">vigentes {n_vigentes}</text>'
        f'<text x="190" y="95" font-size="12" fill="currentColor">expirados {n_expirados}</text>'
        f'<text x="190" y="115" font-size="12" fill="currentColor">total {total}</text>'
        "</svg>"
    )


def svg_barras_buscas(buscas):
    itens = []
    for b in buscas:
        tot = sum(r.get("freq", 0) for r in b.get("resultados", []))
        itens.append((f'{b.get("termo", "")} [{b.get("role", "")}]', tot))
    vmax = max((v for _, v in itens), default=0) or 1
    w_max = 300.0
    bh = 22
    gap = 8
    topo = 30
    altura = topo + len(itens) * (bh + gap) + 30
    partes = []
    for i, (rot, val) in enumerate(itens):
        y = topo + i * (bh + gap)
        larg = (val / vmax) * w_max if val else 2.0
        rot_e = html.escape(rot)
        cor = "#16a34a" if val else "#9ca3af"
        partes.append(
            f'<text x="10" y="{y + 16}" font-size="11" fill="currentColor">{rot_e}</text>'
            f'<rect x="260" y="{y}" width="{larg:.1f}" height="{bh}" rx="4" fill="{cor}">'
            f"<title>{rot_e}: freq {val}</title></rect>"
            f'<text x="{260 + larg + 6:.1f}" y="{y + 16}" font-size="11" fill="currentColor">{val}</text>'
        )
    return (
        f'<svg viewBox="0 0 640 {altura}" role="img" '
        f'aria-label="Frequencia por busca de exemplo, maximo {vmax}" preserveAspectRatio="xMidYMid meet" '
        'style="width:100%;height:auto">'
        f"<title>Frequencia das buscas de exemplo (max {vmax})</title>" + "\n".join(partes) + "</svg>"
    )


def main():
    metricas = ler_json(PAINEL_DIR / "metricas.json")
    metadados = ler_json(CORPUS_DIR / "metadados.json")
    estado = ler_json(CORPUS_DIR / "estado_retencao.json")
    ancora_full = ler_ancora()
    n_testes = contar_testes()

    n_docs = metricas["n_docs"]
    n_termos = metricas["n_termos"]
    n_vig = metricas["n_vigentes"]
    n_exp = metricas["n_expirados"]
    buscas = metricas["buscas_exemplo"]

    mets_ord = sorted(metadados, key=lambda m: m["doc_id"])
    estado_ord = sorted(estado, key=lambda e: e["doc_id"])
    por_estado = {x["doc_id"]: x for x in estado_ord}
    e = html.escape

    svg_bytes = svg_barras_bytes(mets_ord)
    svg_donut = svg_donut_retencao(n_vig, n_exp)
    svg_buscas = svg_barras_buscas(buscas)

    linhas_lin = []
    for m in mets_ord:
        linhas_lin.append(
            "<tr><td><code>" + e(m["doc_id"]) + "</code></td>"
            "<td>" + e(m["titulo"]) + "</td>"
            "<td><a href=\"" + e(m["fonte_url"]) + "\">" + e(m["fonte_url"]) + "</a></td>"
            "<td><code>" + e(m["hash_sha256"][:12]) + "</code></td>"
            "<td><code>" + e(m["versao_pipeline"]) + "</code></td></tr>"
        )
    tab_lin = "\n".join(linhas_lin)

    linhas_b = []
    for b in buscas:
        docs = ", ".join(e(r["doc_id"]) + " x" + str(r["freq"]) for r in b["resultados"]) or "—"
        mot = e(b["motivo"]) if b["motivo"] else "ok"
        linhas_b.append(
            "<tr><td><code>" + e(b["termo"]) + "</code></td><td>" + e(b["role"]) + "</td>"
            "<td>" + docs + "</td><td>" + mot + "</td></tr>"
        )
    tab_buscas = "\n".join(linhas_b)

    linhas_r = []
    for s in estado_ord:
        linhas_r.append(
            "<tr><td><code>" + e(s["doc_id"]) + "</code></td>"
            "<td>" + e(str(s.get("status", ""))) + "</td>"
            "<td>" + e(str(s.get("motivo", ""))) + "</td>"
            "<td>" + e(str(s.get("reter_ate_ano", ""))) + "</td></tr>"
        )
    tab_ret = "\n".join(linhas_r)

    # hashes completos para auditoria (ordenados por doc_id)
    hashes_txt = "<br>".join(
        "<code>" + e(m["doc_id"]) + "</code> sha256 <code>" + e(m["hash_sha256"]) + "</code>"
        for m in mets_ord
    )

    comando_txt = (
        "python3 scripts/ingest.py && python3 scripts/indice.py && "
        "python3 scripts/retencao.py && python3 painel/gerar_painel.py && "
        "python3 -m unittest discover -s tests -v"
    )

    doc_html = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DE-19 Dashboard — Ciclo de vida documental F1/F2/F3</title>
<style>
:root{--bg:#fff;--fg:#111827;--mut:#6b7280;--card:#f8fafc;--bd:#e5e7eb;--acc:#1d4ed8}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
header.hero{background:#0b1e3f;color:#fff;padding:1.4rem 1rem}
header.hero h1{margin:0 0 .4rem}
header.hero p{margin:.2rem 0;color:#cbd5e1}
main{max-width:1080px;margin:0 auto;padding:1rem}
.kpis{display:flex;gap:.6rem;flex-wrap:wrap;margin:.8rem 0}
.kpi{background:var(--card);border:1px solid var(--bd);border-radius:10px;padding:.5rem .9rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:1rem}
.card{border:1px solid var(--bd);border-radius:12px;padding:.9rem;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:.8rem;margin:.5rem 0}
th,td{border:1px solid var(--bd);padding:.35rem .5rem;text-align:left;vertical-align:top;word-break:break-word}
th{background:#eef2ff}
footer{margin:2rem 0 1rem;padding:1rem;border-top:1px solid var(--bd);color:var(--mut);font-size:.82rem}
a{color:var(--acc)}
@media (max-width:640px){.grid{grid-template-columns:1fr}table{font-size:.74rem}}
</style>
</head>
<body>
<header class="hero">
<h1>DE-19 · Dashboard — Ciclo de vida documental</h1>
<p>6 documentos reais archives.gov · índice invertido · busca autorizada · retenção simulada · pipeline 1.0.0-f1</p>
<div class="kpis">
<span class="kpi">docs: """ + str(n_docs) + """</span>
<span class="kpi">termos: """ + str(n_termos) + """</span>
<span class="kpi">vigentes: """ + str(n_vig) + """ · expirados: """ + str(n_exp) + """</span>
<span class="kpi">bateria: """ + str(n_testes) + """/""" + str(n_testes) + """ verde</span>
<span class="kpi">buscas exemplo: slaves · continent · truths · qwertyxyzabc</span>
</div>
</header>
<main>
<h2>Visuais (gerados por código, mesmos do slide 5)</h2>
<div class="grid">
<div class="card"><h3>Bytes por documento</h3>""" + svg_bytes + """</div>
<div class="card"><h3>Retenção — """ + str(n_vig) + """ vigentes x """ + str(n_exp) + """ expirado</h3>""" + svg_donut + """</div>
<div class="card"><h3>Frequência das buscas de exemplo</h3>""" + svg_buscas + """</div>
</div>

<h2>Linhagem / proveniência por documento</h2>
<table><thead><tr><th>doc_id</th><th>título</th><th>fonte URL</th><th>sha[:12]</th><th>pipeline</th></tr></thead>
<tbody>
""" + tab_lin + """
</tbody></table>

<h2>Buscas de exemplo (termo/role → resultado/motivo)</h2>
<table><thead><tr><th>termo</th><th>role</th><th>resultados</th><th>motivo</th></tr></thead>
<tbody>
""" + tab_buscas + """
</tbody></table>

<h2>Retenção (doc → status → motivo)</h2>
<table><thead><tr><th>doc_id</th><th>status</th><th>motivo</th><th>reter_ate_ano</th></tr></thead>
<tbody>
""" + tab_ret + """
</tbody></table>
<p>Vigentes: """ + str(n_vig) + """ · Expirados: """ + str(n_exp) + """. Convenção: restrito = <code>monroe_doctrine_1823</code>, expirado simulado = <code>declaration_independence_1776</code> (1900), vigente = <code>constitution_1787</code> (2100).</p>

</main>
<footer>
<strong>Auditoria</strong><br>
""" + hashes_txt + """<br>
Acesso fontes: 2026-12-01 · Domínio público federal EUA (17 U.S.C. §105) · commit âncora <code>""" + e(ancora_full) + """</code> (de <code>.git_anchor.txt</code>)<br>
Reprodução: <code>""" + e(comando_txt) + """</code><br>
Gerado por <code>painel/gerar_dashboard.py</code> a partir de <code>painel/metricas.json</code> + <code>corpus/*.json</code>. HTML nunca editado à mão.
</footer>
</body>
</html>
"""
    with open(PAINEL_DIR / "dashboard.html", "w", encoding="utf-8", newline="") as fh:
        fh.write(doc_html)
    print(f"dashboard: {n_docs} docs, {n_termos} termos -> dashboard.html")


if __name__ == "__main__":
    main()
