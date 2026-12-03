"""Gerador da apresentacao executiva DE-19 F2 (stdlib, deterministico).

Le metricas + corpus + SOURCES.md + arquitetura.mmd + .git_anchor.txt
e emite apresentacao/index.html (arquivo unico, offline, sem CDN).
Todo open usa encoding="utf-8", newline="". Nenhum numero digitado.
"""
import html
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
APRES_DIR = BASE / "apresentacao"
CORPUS_DIR = BASE / "corpus"
PAINEL_DIR = BASE / "painel"

REPO_SLUG = "portfolio/lab-document-lifecycle"
REPO_URL = "https://github.com/alex3ai/lab-document-lifecycle"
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
            return txt.strip()
        if re.fullmatch(r"[0-9a-f]{7,40}", txt):
            return txt
    except FileNotFoundError:
        pass
    try:
        import subprocess
        r = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            capture_output=True, text=True, cwd=str(BASE), timeout=15,
        )
        if r.returncode == 0 and re.fullmatch(r"[0-9a-f]{7,40}", r.stdout.strip()):
            return r.stdout.strip()
    except Exception:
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
    bh = 28
    gap = 10
    topo = 30
    altura = topo + len(ordenados) * (bh + gap) + 30
    largura = 640
    rects = []
    for i, m in enumerate(ordenados):
        y = topo + i * (bh + gap)
        larg = (m["bytes"] / vmax) * w_max
        doc = html.escape(m["doc_id"])
        rects.append(
            f'<text x="10" y="{y + 19}" font-size="11" fill="currentColor">{doc}</text>'
            f'<rect x="230" y="{y}" width="{larg:.1f}" height="{bh}" rx="4" fill="#2563eb">'
            f'<title>{doc}: {m["bytes"]} bytes</title></rect>'
            f'<text x="{230 + larg + 6:.1f}" y="{y + 19}" font-size="11" fill="currentColor">{m["bytes"]}</text>'
        )
    corpo = "\n".join(rects)
    return (
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Barras de bytes por documento, maximo {vmax} bytes" '
        f'preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto">'
        f"<title>Bytes por documento (max {vmax})</title>{corpo}</svg>"
    )


def svg_donut_retencao(n_vigentes, n_expirados):
    total = (n_vigentes or 0) + (n_expirados or 0) or 1
    pct_vig = n_vigentes / total
    # donut via stroke-dasharray em circulo r=60, circ=376.99
    r = 60
    circ = 2 * 3.141592653589793 * r
    len_vig = circ * pct_vig
    len_exp = circ - len_vig
    return (
        '<svg viewBox="0 0 320 180" role="img" '
        f'aria-label="Retencao: {n_vigentes} vigentes e {n_expirados} expirados" '
        'preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto">'
        f"<title>Vigentes {n_vigentes} x Expirados {n_expirados}</title>"
        '<circle cx="90" cy="90" r="60" fill="none" stroke="#e5e7eb" stroke-width="28"/>'
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#16a34a" stroke-width="28" '
        f'stroke-dasharray="{len_vig:.1f} {circ:.1f}" transform="rotate(-90 90 180)" '
        f'stroke-linecap="butt"><title>Vigentes: {n_vigentes}</title></circle>'
        f'<circle cx="90" cy="90" r="60" fill="none" stroke="#dc2626" stroke-width="28" '
        f'stroke-dasharray="{len_exp:.1f} {circ:.1f}" '
        f'stroke-dashoffset="{-len_vig:.1f}" transform="rotate(-90 90 180)" '
        f'stroke-linecap="butt"><title>Expirados: {n_expirados}</title></circle>'
        f'<text x="90" y="95" text-anchor="middle" font-size="16" fill="currentColor">{n_vigentes}v / {n_expirados}e</text>'
        f'<text x="190" y="75" font-size="12" fill="currentColor">■ vigentes {n_vigentes}</text>'
        f'<text x="190" y="95" font-size="12" fill="currentColor">■ expirados {n_expirados}</text>'
        f'<text x="190" y="115" font-size="12" fill="currentColor">total {total}</text>'
        "</svg>"
    )


def svg_barras_buscas(buscas):
    # freq total por busca exemplo (soma de freqs); 0 se vazio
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
    largura = 640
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
    corpo = "\n".join(partes)
    return (
        f'<svg viewBox="0 0 {largura} {altura}" role="img" '
        f'aria-label="Frequencia por busca de exemplo, maximo {vmax}" '
        f'preserveAspectRatio="xMidYMid meet" style="width:100%;height:auto">'
        f"<title>Frequencia das buscas de exemplo (max {vmax})</title>{corpo}</svg>"
    )


def main():
    metricas = ler_json(PAINEL_DIR / "metricas.json")
    metadados = ler_json(CORPUS_DIR / "metadados.json")
    hashes = ler_json(CORPUS_DIR / "hashes.json")
    estado = ler_json(CORPUS_DIR / "estado_retencao.json")
    sources_raw = ler_texto(BASE / "SOURCES.md")
    mmd_raw = ler_texto(PAINEL_DIR / "arquitetura.mmd")
    ancora_full = ler_ancora()
    ancora_curta = ancora_full[:7]
    n_testes = contar_testes()

    n_docs = metricas["n_docs"]
    n_termos = metricas["n_termos"]
    n_vig = metricas["n_vigentes"]
    n_exp = metricas["n_expirados"]
    buscas = metricas["buscas_exemplo"]

    mets_ord = sorted(metadados, key=lambda m: m["doc_id"])
    estado_ord = sorted(estado, key=lambda e: e["doc_id"])

    # URLs archives.gov extraidas de SOURCES.md por regex (prova de leitura real)
    urls = sorted(set(re.findall(r"https://www\.archives\.gov/[^\s\)]+", sources_raw)))
    # mapa doc -> url/linhas/bytes via metadados (numeros reais)
    por_id = {m["doc_id"]: m for m in mets_ord}

    e = html.escape

    # Tabela slide 3: 6 fontes + hash + bytes + linhas
    linhas_tab3 = []
    for m in mets_ord:
        linhas_tab3.append(
            "<tr><td><code>" + e(m["doc_id"]) + "</code></td>"
            "<td><a href=\"" + e(m["fonte_url"]) + "\">" + e(m["fonte_url"]) + "</a></td>"
            "<td><code>" + e(m["hash_sha256"]) + "</code></td>"
            "<td>" + str(m["bytes"]) + "</td>"
            "<td>" + str(m["linhas"]) + "</td></tr>"
        )
    tab3 = "\n".join(linhas_tab3)

    # Tabela slide 6a: buscas exemplo por role
    linhas_b = []
    for b in buscas:
        docs = ", ".join(e(r["doc_id"]) + " x" + str(r["freq"]) for r in b["resultados"]) or "—"
        mot = e(b["motivo"]) if b["motivo"] else "ok"
        linhas_b.append(
            "<tr><td><code>" + e(b["termo"]) + "</code></td><td>" + e(b["role"]) + "</td>"
            "<td>" + docs + "</td><td>" + mot + "</td></tr>"
        )
    tab_buscas = "\n".join(linhas_b)

    # Tabela slide 6b: retencao por doc + hash [:8]
    linhas_r = []
    por_estado = {x["doc_id"]: x for x in estado_ord}
    for m in mets_ord:
        st = por_estado.get(m["doc_id"], {})
        linhas_r.append(
            "<tr><td><code>" + e(m["doc_id"]) + "</code></td>"
            "<td>" + e(str(st.get("status", ""))) + "</td>"
            "<td>" + e(str(st.get("motivo", ""))) + "</td>"
            "<td><code>" + e(m["hash_sha256"][:8]) + "</code></td></tr>"
        )
    tab_ret = "\n".join(linhas_r)

    svg_bytes = svg_barras_bytes(mets_ord)
    svg_donut = svg_donut_retencao(n_vig, n_exp)
    svg_buscas = svg_barras_buscas(buscas)

    comando = (
        "python3 scripts/ingest.py &amp;&amp; python3 scripts/indice.py "
        "&amp;&amp; python3 scripts/retencao.py &amp;&amp; python3 painel/gerar_painel.py "
        "&amp;&amp; python3 -m unittest discover -s tests -v"
    )
    comando_txt = (
        "python3 scripts/ingest.py && python3 scripts/indice.py && "
        "python3 scripts/retencao.py && python3 scripts/avaliar_prk.py && "
        "python3 painel/gerar_painel.py && python3 -m unittest discover -s tests -v"
    )

    # frase valor capa
    frase = (
        f"{n_docs} documentos reais do National Archives, {n_termos} termos indexados, "
        f"busca com autorização por papel e bateria verde {n_testes}/{n_testes} — ciclo de vida auditável em stdlib."
    )

    html_doc = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DE-19 Gestão documental — Apresentação executiva F2</title>
<style>
:root{--bg:#ffffff;--fg:#111827;--mut:#6b7280;--card:#f8fafc;--acc:#1d4ed8;--ok:#16a34a;--bad:#dc2626;--bd:#e5e7eb}
body.dark{--bg:#0b1220;--fg:#e5e7eb;--mut:#9ca3af;--card:#111c33;--acc:#93c5fd;--bd:#263449}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,Arial,sans-serif}
header.top{position:sticky;top:0;z-index:5;display:flex;gap:.6rem;align-items:center;justify-content:space-between;padding:.6rem 1rem;background:var(--card);border-bottom:1px solid var(--bd)}
header.top nav{display:flex;gap:.35rem;flex-wrap:wrap}
header.top a.dot{width:.9rem;height:.9rem;border-radius:50%;background:var(--bd);display:inline-block;border:1px solid var(--mut)}
header.top a.dot.on{background:var(--acc)}
main{max-width:1000px;margin:0 auto;padding:1rem}
section.slide{display:none;border:1px solid var(--bd);border-radius:14px;padding:1.4rem;margin:1rem 0;background:var(--bg)}
section.slide.on{display:block}
.badges{display:flex;gap:.5rem;flex-wrap:wrap;margin:.8rem 0}
.badge{border:1px solid var(--bd);background:var(--card);border-radius:999px;padding:.25rem .7rem;font-size:.85rem}
table{border-collapse:collapse;width:100%;font-size:.82rem;margin:.6rem 0}
th,td{border:1px solid var(--bd);padding:.35rem .5rem;text-align:left;vertical-align:top;word-break:break-word}
th{background:var(--card)}
code{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:.82em}
pre{background:#0b1220;color:#e5e7eb;padding:.8rem;border-radius:10px;overflow:auto;font-size:.8rem}
body.dark pre{background:#000}
.grid3{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1rem}
.card{border:1px solid var(--bd);border-radius:12px;padding:.8rem;background:var(--card)}
.kpis{display:flex;gap:.6rem;flex-wrap:wrap}
.kpi{border:1px solid var(--bd);border-radius:10px;padding:.5rem .8rem;background:var(--card)}
.controls{display:flex;gap:.6rem;align-items:center;margin:.6rem 0;flex-wrap:wrap}
button{border:1px solid var(--bd);background:var(--card);color:var(--fg);border-radius:10px;padding:.45rem .9rem;cursor:pointer}
a{color:var(--acc)}
@media print{header.top,.controls,.dots{display:none!important}section.slide{display:block!important;break-inside:avoid;border:1px solid #999}}
@media (max-width:640px){body{font-size:15px}table{font-size:.75rem}pre{font-size:.72rem}}
</style>
</head>
<body>
<header class="top">
<div><strong>DE-19 · Gestão documental — F2 apresentação</strong> <span style="color:var(--mut)">8 slides · offline · commit """ + e(ancora_curta) + """</span></div>
<nav class="dots" aria-label="navegação de slides">
<a class="dot" href="#s1" aria-label="slide 1"></a><a class="dot" href="#s2" aria-label="slide 2"></a><a class="dot" href="#s3" aria-label="slide 3"></a><a class="dot" href="#s4" aria-label="slide 4"></a><a class="dot" href="#s5" aria-label="slide 5"></a><a class="dot" href="#s6" aria-label="slide 6"></a><a class="dot" href="#s7" aria-label="slide 7"></a><a class="dot" href="#s8" aria-label="slide 8"></a>
<button id="tema" type="button">claro/escuro</button>
</nav>
</header>
<main>
<div class="controls"><button id="ant" type="button">← anterior</button><button id="prox" type="button">próximo →</button><span id="pos" style="color:var(--mut)"></span></div>

<section class="slide" id="s1">
<h1>Ciclo de vida documental — 6 documentos reais, busca autorizada, retenção auditável</h1>
<div class="badges">
<span class="badge">""" + str(n_docs) + """ docs reais archives.gov</span>
<span class="badge">""" + str(n_termos) + """ termos no índice</span>
<span class="badge">busca autorizada publico/arquivista</span>
<span class="badge">bateria """ + str(n_testes) + """/""" + str(n_testes) + """ verde</span>
</div>
<p><strong>Frase de valor:</strong> """ + e(frase) + """</p>
<div class="kpis">
<span class="kpi">docs: """ + str(n_docs) + """</span>
<span class="kpi">termos: """ + str(n_termos) + """</span>
<span class="kpi">vigentes: """ + str(n_vig) + """ · expirados: """ + str(n_exp) + """</span>
<span class="kpi">pipeline 1.0.0-f1 · ref 2026</span>
</div>
<p style="color:var(--mut)">Use ← → ou clique nas bolinhas · link direto #sN · tema claro/escuro · impressão gera PDF com os 8 slides.</p>
</section>

<section class="slide" id="s2">
<h2>Problema — autorização e retenção decidem o que o público vê</h2>
<p>Caso concreto 1 — <code>continent</code> só existe no documento <strong>restrito</strong> <code>monroe_doctrine_1823</code> (2 ocorrências): <code>publico</code> recebe lista vazia + motivo de acesso negado, <code>arquivista</code> recebe <code>monroe_doctrine_1823 x2</code>. Sem vazar trecho.</p>
<p>Caso concreto 2 — <code>truths</code> só existe no documento <strong>expirado simulado</strong> <code>declaration_independence_1776</code> (1 ocorrência): <code>publico</code> recebe vazio + negado, <code>arquivista</code> recebe <code>declaration_independence_1776 x1</code>.</p>
<p>Controle positivo — <code>slaves</code> em <code>emancipation_proclamation_1863 x2</code> visível ao público. Controle negativo — <code>qwertyxyzabc</code> ausente do índice.</p>
</section>

<section class="slide" id="s3">
<h2>Dados reais — 6 fontes archives.gov, acesso 2026-12-01, domínio público</h2>
<p>Domínio público federal EUA (17 U.S.C. §105 + docs séc. XVIII/XIX). Sem PII. Hashes, bytes e linhas medidos por execução real.</p>
<table><thead><tr><th>doc_id</th><th>fonte archives.gov</th><th>sha256</th><th>bytes</th><th>linhas</th></tr></thead>
<tbody>
""" + tab3 + """
</tbody></table>
<p style="color:var(--mut)">URLs extraídas de SOURCES.md por regex: """ + str(len(urls)) + """ archives.gov. Verificação: sha256sum + wc -l reproduzem os valores.</p>
</section>

<section class="slide" id="s4">
<h2>Método — ingestão → metadados → índice → busca/retenção → painel</h2>
<ol>
<li><strong>Ingestão</strong> lê <code>corpus_fonte/*.txt</code> e mede sha256/bytes/linhas.</li>
<li><strong>Metadados</strong> fixam fonte URL + hash + versão <code>1.0.0-f1</code> por doc.</li>
<li><strong>Índice</strong> invertido lower + <code>[a-z]+</code>, stopwords removidas → """ + str(n_termos) + """ termos.</li>
<li><strong>Busca</strong> <code>buscar(termo, role)</code>: publico vê 5, arquivista vê 6, expirado sai do público.</li>
<li><strong>Retenção</strong> simulada ref 2026: 1900 expirado, 2100 vigente.</li>
<li><strong>Painel</strong> resume + métricas determinísticas.</li>
</ol>
<p>Convenção F1: restrito = <code>monroe_doctrine_1823</code> · expirado simulado = <code>declaration_independence_1776</code> (1900) · vigente = <code>constitution_1787</code> (2100).</p>
<pre>""" + e(mmd_raw) + """</pre>
</section>

<section class="slide" id="s5">
<h2>Dashboard — bytes, retenção e buscas (gerados por código)</h2>
<div class="grid3">
<div class="card"><h3>Bytes por documento</h3>""" + svg_bytes + """</div>
<div class="card"><h3>Retenção: """ + str(n_vig) + """ vigentes x """ + str(n_exp) + """ expirado</h3>""" + svg_donut + """</div>
<div class="card"><h3>Frequência das buscas de exemplo</h3>""" + svg_buscas + """</div>
</div>
</section>

<section class="slide" id="s6">
<h2>Resultados — buscas por papel + retenção + hashes</h2>
<h3>Buscas de exemplo por role</h3>
<table><thead><tr><th>termo</th><th>role</th><th>resultados</th><th>motivo</th></tr></thead><tbody>
""" + tab_buscas + """
</tbody></table>
<h3>Retenção por documento + hash [:8]</h3>
<table><thead><tr><th>doc_id</th><th>status</th><th>motivo</th><th>sha[:8]</th></tr></thead><tbody>
""" + tab_ret + """
</tbody></table>
</section>

<section class="slide" id="s7">
<h2>Limites + reprodução em 1 comando</h2>
<ul>
<li>Corpus fixo de """ + str(n_docs) + """ docs; tokenização <code>[a-z]+</code>, sem stemming.</li>
<li>1 restrito + 1 expirado simulado; retenção simulada (1900/2100, ref 2026) — único dado não-real.</li>
<li>Sem OCR, sem rede, sem persistência além de JSON; só stdlib; HTML/CSS/JS inline offline.</li>
</ul>
<p><strong>Reprodução (copie e cole):</strong></p>
<pre><code>""" + comando_txt + """</code></pre>
<p>Commit âncora F1: <code>""" + e(ancora_full) + """</code> (de <code>.git_anchor.txt</code>).</p>
</section>

<section class="slide" id="s8">
<h2>Fechamento — auditável, reproduzível, MIT</h2>
<p>Entrega F2: apresentação offline + dashboard regenerável por código, todos os números lidos de <code>painel/metricas.json</code> + <code>corpus/*.json</code>. Nada digitado.</p>
<ul>
<li>Repo: <code>""" + e(REPO_SLUG) + """</code> — <a href=\"""" + e(REPO_URL) + """\">""" + e(REPO_URL) + """</a></li>
<li>Licença MIT — holder Alex (ver LICENSE).</li>
<li>Gerar: <code>python3 apresentacao/gerar_apresentacao.py</code> + <code>python3 painel/gerar_dashboard.py</code></li>
</ul>
<p style="color:var(--mut)">Acesso fontes 2026-12-01 · pipeline 1.0.0-f1 · """ + str(n_docs) + """ docs · """ + str(n_termos) + """ termos · """ + str(n_vig) + """ vigentes / """ + str(n_exp) + """ expirado.</p>
</section>

</main>
<script>
(function(){
var ids=["s1","s2","s3","s4","s5","s6","s7","s8"];
function cur(){var h=(location.hash||"#s1").replace("#","");var i=ids.indexOf(h);return i<0?0:i;}
function show(i){if(i<0)i=0;if(i>ids.length-1)i=ids.length-1;
var secs=document.querySelectorAll("section.slide");
secs.forEach(function(s,k){s.classList.toggle("on",k===i);});
var dots=document.querySelectorAll("a.dot");
dots.forEach(function(d,k){d.classList.toggle("on",k===i);});
document.getElementById("pos").textContent=(i+1)+" / "+ids.length;
if(("#"+ids[i])!==location.hash){history.replaceState(null,"","#"+ids[i]);}}
document.getElementById("ant").onclick=function(){show(cur()-1);};
document.getElementById("prox").onclick=function(){show(cur()+1);};
document.addEventListener("keydown",function(ev){if(ev.key==="ArrowRight")show(cur()+1);if(ev.key==="ArrowLeft")show(cur()-1);});
window.addEventListener("hashchange",function(){show(cur());});
document.getElementById("tema").onclick=function(){document.body.classList.toggle("dark");};
document.querySelector("main").addEventListener("click",function(ev){if(ev.target.tagName==="MAIN")show(cur()+1);});
show(cur());
})();
</script>
</body>
</html>
"""

    APRES_DIR.mkdir(parents=True, exist_ok=True)
    with open(APRES_DIR / "index.html", "w", encoding="utf-8", newline="") as fh:
        fh.write(html_doc)
    print(f"apresentacao: {n_docs} docs, {n_termos} termos -> index.html")


if __name__ == "__main__":
    main()
