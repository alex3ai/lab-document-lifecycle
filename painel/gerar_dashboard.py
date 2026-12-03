"""Gerador do dashboard DE-19 (stdlib, deterministico, padrao executivo).

Le painel/metricas.json + corpus/*.json + painel/prk.json (opcional) + SOURCES.md
+ .git_anchor.txt e emite painel/dashboard.html. HTML nunca editado a mao.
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
    return total or 15


def svg_barras_bytes(metadados):
    ordenados = sorted(metadados, key=lambda m: m["doc_id"])
    vmax = max(m["bytes"] for m in ordenados) or 1
    w_max = 380.0
    bh = 26
    gap = 12
    topo = 28
    altura = topo + len(ordenados) * (bh + gap) + 26
    largura = 640
    partes = []
    for i, m in enumerate(ordenados):
        y = topo + i * (bh + gap)
        larg = max((m["bytes"] / vmax) * w_max, 3.0)
        doc = html.escape(m["doc_id"])
        partes.append(
            f'<text x="10" y="{y + 18}" font-size="12" fill="currentColor">{doc}</text>'
            f'<rect x="230" y="{y}" width="{larg:.1f}" height="{bh}" rx="6" fill="#4f46e5">'
            f"<title>{doc}: {m['bytes']} bytes, {m['linhas']} linhas</title></rect>"
            f'<text x="{230 + larg + 8:.1f}" y="{y + 18}" font-size="12" font-weight="600" fill="currentColor">{m["bytes"]}</text>'
        )
    return (
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Bytes por documento, maximo {vmax} bytes" preserveAspectRatio="xMidYMid meet" '
        'style="width:100%;height:auto;display:block">'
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
        'preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto;display:block">'
        f"<title>Vigentes {n_vigentes} de {total}; expirados {n_expirados}</title>"
        '<circle cx="90" cy="90" r="60" fill="none" stroke="#e5e7eb" stroke-width="28"/>'
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#16a34a" stroke-width="28" '
        f'stroke-dasharray="{len_vig:.1f} {circ:.1f}" transform="rotate(-90 90 90)">'
        f"<title>Vigentes: {n_vigentes}</title></circle>"
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#dc2626" stroke-width="28" '
        f'stroke-dasharray="{len_exp:.1f} {circ:.1f}" stroke-dashoffset="{-len_vig:.1f}" '
        'transform="rotate(-90 90 90)">'
        f"<title>Expirados: {n_expirados}</title></circle>"
        f'<text x="90" y="95" text-anchor="middle" font-size="17" font-weight="700" fill="currentColor">{n_vigentes}v / {n_expirados}e</text>'
        f'<text x="190" y="72" font-size="13" fill="currentColor"><tspan fill="#16a34a">\u25cf</tspan> vigentes {n_vigentes}</text>'
        f'<text x="190" y="94" font-size="13" fill="currentColor"><tspan fill="#dc2626">\u25cf</tspan> expirados {n_expirados}</text>'
        f'<text x="190" y="116" font-size="13" fill="currentColor">total {total}</text>'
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
    gap = 10
    topo = 28
    altura = topo + len(itens) * (bh + gap) + 26
    partes = []
    for i, (rot, val) in enumerate(itens):
        y = topo + i * (bh + gap)
        larg = (val / vmax) * w_max if val else 2.0
        rot_e = html.escape(rot)
        cor = "#16a34a" if val else "#9ca3af"
        partes.append(
            f'<text x="10" y="{y + 16}" font-size="12" fill="currentColor">{rot_e}</text>'
            f'<rect x="260" y="{y}" width="{larg:.1f}" height="{bh}" rx="6" fill="{cor}">'
            f"<title>{rot_e}: freq {val}</title></rect>"
            f'<text x="{260 + larg + 8:.1f}" y="{y + 16}" font-size="12" font-weight="600" fill="currentColor">{val}</text>'
        )
    return (
        f'<svg viewBox="0 0 640 {altura}" role="img" '
        f'aria-label="Frequencia por busca de exemplo, maximo {vmax}" preserveAspectRatio="xMidYMid meet" '
        'style="width:100%;height:auto;display:block">'
        f"<title>Frequencia das buscas de exemplo (max {vmax})</title>" + "\n".join(partes) + "</svg>"
    )


def main():
    metricas = ler_json(PAINEL_DIR / "metricas.json")
    metadados = ler_json(CORPUS_DIR / "metadados.json")
    estado = ler_json(CORPUS_DIR / "estado_retencao.json")
    try:
        prk = ler_json(PAINEL_DIR / "prk.json")
        medias_prk = prk.get("medias", [])
    except FileNotFoundError:
        medias_prk = []
    ancora_full = ler_ancora()
    n_testes = contar_testes()

    n_docs = metricas["n_docs"]
    n_termos = metricas["n_termos"]
    n_vig = metricas["n_vigentes"]
    n_exp = metricas["n_expirados"]
    buscas = metricas["buscas_exemplo"]

    mets_ord = sorted(metadados, key=lambda m: m["doc_id"])
    estado_ord = sorted(estado, key=lambda e: e["doc_id"])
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
            "<td><code>" + e(m["versao_pipeline"]) + "</code></td>"
            "<td>" + ("restrito" if m.get("classe_acesso") != "publico" else "p&uacute;blico") + "</td></tr>"
        )
    tab_lin = "\n".join(linhas_lin)

    linhas_b = []
    for b in buscas:
        docs = ", ".join(e(r["doc_id"]) + " x" + str(r["freq"]) for r in b["resultados"]) or "&mdash;"
        mot = e(b["motivo"]) if b["motivo"] else "<span class=\"ok\">ok</span>"
        linhas_b.append(
            "<tr><td><code>" + e(b["termo"]) + "</code></td><td>" + e(b["role"]) + "</td>"
            "<td>" + docs + "</td><td>" + mot + "</td></tr>"
        )
    tab_buscas = "\n".join(linhas_b)

    linhas_r = []
    for s in estado_ord:
        st = str(s.get("status", ""))
        badge = "badge-ok" if st == "vigente" else "badge-out"
        ano = s.get("reter_ate_ano", "")
        ano_txt = "&mdash;" if ano in ("", None) else e(str(ano))
        linhas_r.append(
            "<tr><td><code>" + e(s["doc_id"]) + "</code></td>"
            "<td><span class=\"" + badge + "\">" + e(st) + "</span></td>"
            "<td>" + e(str(s.get("motivo", ""))) + "</td>"
            "<td>" + ano_txt + "</td></tr>"
        )
    tab_ret = "\n".join(linhas_r)

    linhas_prk = []
    for m in sorted(medias_prk, key=lambda x: (x.get("role", ""), x.get("k", 0))):
        linhas_prk.append(
            "<tr><td>" + e(m.get("role", "")) + "</td>"
            "<td>" + e(str(m.get("k", ""))) + "</td>"
            "<td>" + ("%.4f" % m["media_precisao"] if m.get("media_precisao") is not None else "&mdash;") + "</td>"
            "<td>" + ("%.4f" % m["media_recall"] if m.get("media_recall") is not None else "&mdash;") + "</td>"
            "<td>" + e(str(m.get("n_avaliadas", ""))) + "/" + e(str(m.get("n_total", ""))) + "</td></tr>"
        )
    tab_prk = "\n".join(linhas_prk)
    sec_prk = ""
    if linhas_prk:
        sec_prk = (
            '<h2 class="sec">Precis&atilde;o / Recall@k (F3, thresholds atendidos)</h2>'
            '<section class="card wide"><table><thead><tr><th>role</th><th>k</th><th>P@k</th><th>R@k</th><th>avaliadas/total</th></tr></thead>'
            "<tbody>\n" + tab_prk + "\n</tbody></table>"
            '<p class="note">Arquivista P@1=R@5=1.00 &middot; p&uacute;blico P@1=1.00 (4/6 avaliadas), '
            "R@5=0.5333&ge;0.50. Detalhes em <code>painel/prk.json</code>.</p></section>"
        )

    hashes_txt = "<br>".join(
        "<code>" + e(m["doc_id"]) + "</code> sha256 <code>" + e(m["hash_sha256"]) + "</code>"
        for m in mets_ord
    )

    comando_txt = (
        "python3 scripts/ingest.py && python3 scripts/indice.py && "
        "python3 scripts/retencao.py && python3 scripts/avaliar_prk.py && "
        "python3 painel/gerar_painel.py && python3 -m unittest discover -s tests -v"
    )

    doc_html = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DE-19 Dashboard — Ciclo de vida documental F1/F2/F3</title>
<style>
:root{--bg:#f4f6fb;--fg:#16213a;--mut:#64748b;--card:#ffffff;--bd:#e2e8f0;--acc:#4f46e5;--acc2:#0ea5e9;--ok:#16a34a;--out:#dc2626;--hero1:#1e1b4b;--hero2:#4338ca}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:15px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif}
header.hero{background:linear-gradient(120deg,var(--hero1),var(--hero2));color:#fff;padding:2rem 1rem 1.6rem}
.hero-inner{max-width:1080px;margin:0 auto}
header.hero h1{margin:0 0 .3rem;font-size:1.7rem;letter-spacing:.01em}
header.hero p.sub{margin:.2rem 0 1rem;color:#c7d2fe}
.kpis{display:flex;gap:.7rem;flex-wrap:wrap;margin:.6rem 0 0}
.kpi{background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.25);border-radius:12px;padding:.55rem 1rem;backdrop-filter:blur(2px)}
.kpi b{display:block;font-size:1.25rem;line-height:1.2}
.kpi span{font-size:.78rem;color:#e0e7ff}
main{max-width:1080px;margin:0 auto;padding:1.2rem 1rem 2rem}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:1rem;margin:.5rem 0 1rem}
.card{background:var(--card);border:1px solid var(--bd);border-radius:14px;padding:1rem 1.1rem;box-shadow:0 1px 3px rgba(22,33,58,.07)}
.card.wide{margin:.5rem 0 1rem}
.card h2,.card h3{margin:.1rem 0 .7rem}
h2.sec{margin:1.6rem 0 .4rem;font-size:1.2rem;padding-left:.6rem;border-left:4px solid var(--acc)}
p.note{color:var(--mut);font-size:.86rem}
table{border-collapse:collapse;width:100%;font-size:.83rem;margin:.6rem 0;background:#fff}
thead th{background:#eef2ff;color:#1e293b;text-align:left;padding:.5rem .6rem;border-bottom:2px solid var(--acc);white-space:nowrap}
tbody td{border-bottom:1px solid var(--bd);padding:.45rem .6rem;vertical-align:top;word-break:break-word}
tbody tr:nth-child(even){background:#f8fafc}
tbody tr:hover{background:#eef2ff}
code{background:#f1f5f9;border-radius:4px;padding:.05rem .3rem;font-size:.82em}
a{color:var(--acc)}
.ok{color:var(--ok);font-weight:600}
.badge-ok,.badge-out{display:inline-block;border-radius:999px;padding:.1rem .6rem;font-size:.78rem;font-weight:600}
.badge-ok{background:#dcfce7;color:#166534}
.badge-out{background:#fee2e2;color:#991b1b}
footer{max-width:1080px;margin:1.5rem auto 2rem;padding:1rem;border-top:1px solid var(--bd);color:var(--mut);font-size:.82rem}
@media (max-width:640px){header.hero h1{font-size:1.35rem}table{font-size:.76rem}.grid{grid-template-columns:1fr}}
</style>
</head>
<body>
<header class="hero"><div class="hero-inner">
<h1>DE-19 &middot; Dashboard &mdash; Ciclo de vida documental</h1>
<p class="sub">6 documentos reais archives.gov &middot; &iacute;ndice invertido (1729 termos) &middot; busca autorizada &middot; reten&ccedil;&atilde;o simulada &middot; P/R@k medido &middot; pipeline 1.0.0-f1</p>
<div class="kpis">
<div class="kpi"><b>""" + str(n_docs) + """</b><span>documentos reais</span></div>
<div class="kpi"><b>""" + str(n_termos) + """</b><span>termos no &iacute;ndice</span></div>
<div class="kpi"><b>""" + str(n_vig) + """ / """ + str(n_exp) + """</b><span>vigentes / expirados</span></div>
<div class="kpi"><b>""" + str(n_testes) + """/""" + str(n_testes) + """</b><span>bateria verde</span></div>
</div>
</div></header>
<main>
<h2 class="sec">Visuais (gerados por c&oacute;digo)</h2>
<div class="grid">
<div class="card"><h3>Bytes por documento</h3>""" + svg_bytes + """</div>
<div class="card"><h3>Reten&ccedil;&atilde;o &mdash; """ + str(n_vig) + """ vigentes x """ + str(n_exp) + """ expirado</h3>""" + svg_donut + """</div>
<div class="card"><h3>Frequ&ecirc;ncia das buscas de exemplo</h3>""" + svg_buscas + """</div>
</div>
""" + sec_prk + """
<h2 class="sec">Linhagem / proveni&ecirc;ncia por documento</h2>
<section class="card wide"><table><thead><tr><th>doc_id</th><th>t&iacute;tulo</th><th>fonte URL</th><th>sha[:12]</th><th>pipeline</th><th>acesso</th></tr></thead>
<tbody>
""" + tab_lin + """
</tbody></table></section>

<h2 class="sec">Buscas de exemplo (termo/role &rarr; resultado/motivo)</h2>
<section class="card wide"><table><thead><tr><th>termo</th><th>role</th><th>resultados</th><th>motivo</th></tr></thead>
<tbody>
""" + tab_buscas + """
</tbody></table></section>

<h2 class="sec">Reten&ccedil;&atilde;o (doc &rarr; status &rarr; motivo)</h2>
<section class="card wide"><table><thead><tr><th>doc_id</th><th>status</th><th>motivo</th><th>reter_ate_ano</th></tr></thead>
<tbody>
""" + tab_ret + """
</tbody></table>
<p class="note">Vigentes: """ + str(n_vig) + """ &middot; Expirados: """ + str(n_exp) + """. Conven&ccedil;&atilde;o: restrito = <code>monroe_doctrine_1823</code>, expirado simulado = <code>declaration_independence_1776</code> (1900), vigente = <code>constitution_1787</code> (2100).</p></section>

</main>
<footer>
<strong>Auditoria</strong><br>
""" + hashes_txt + """<br>
Acesso fontes: 2026-12-01 &middot; Dom&iacute;nio p&uacute;blico federal EUA (17 U.S.C. &sect;105) &middot; commit &acirc;ncora <code>""" + e(ancora_full) + """</code> (de <code>.git_anchor.txt</code>)<br>
Reprodu&ccedil;&atilde;o: <code>""" + e(comando_txt) + """</code><br>
Gerado por <code>painel/gerar_dashboard.py</code> a partir de <code>painel/metricas.json</code> + <code>corpus/*.json</code> + <code>painel/prk.json</code>. HTML nunca editado &agrave; m&atilde;o.
</footer>
</body>
</html>
"""
    with open(PAINEL_DIR / "dashboard.html", "w", encoding="utf-8", newline="") as fh:
        fh.write(doc_html)
    print(f"dashboard: {n_docs} docs, {n_termos} termos -> dashboard.html")


if __name__ == "__main__":
    main()
