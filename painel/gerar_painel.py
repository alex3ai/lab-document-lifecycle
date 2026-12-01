"""Gera painel/resumo.md + painel/metricas.json a partir de corpus/."""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
import busca

PAINEL_DIR = BASE / "painel"
CORPUS_DIR = BASE / "corpus"


def carregar(rel):
    with open(CORPUS_DIR / rel, encoding="utf-8", newline="") as fh:
        return json.load(fh)


def main():
    metadados = carregar("metadados.json")
    indice = carregar("indice.json")
    estado = carregar("estado_retencao.json")
    n_docs = len(metadados)
    n_termos = len(indice)
    exemplos = [
        ("slaves", "publico"),
        ("continent", "publico"),
        ("continent", "arquivista"),
        ("truths", "publico"),
        ("truths", "arquivista"),
        ("qwertyxyzabc", "publico"),
    ]
    buscas = []
    for termo, role in exemplos:
        saida = busca.buscar(termo, role)
        buscas.append({"termo": termo, "role": role, **saida})
    expirados = [e["doc_id"] for e in estado if e["status"] == "expirado"]
    vigentes = [e["doc_id"] for e in estado if e["status"] == "vigente"]
    metricas = {
        "n_docs": n_docs,
        "n_termos": n_termos,
        "n_expirados": len(expirados),
        "n_vigentes": len(vigentes),
        "buscas_exemplo": buscas,
        "estado_retencao": estado,
    }
    PAINEL_DIR.mkdir(parents=True, exist_ok=True)
    with open(PAINEL_DIR / "metricas.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(metricas, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    linhas = [
        "# Resumo — Ciclo de vida documental F1",
        "",
        f"Documentos: {n_docs} | Termos no índice: {n_termos}",
        f"Vigentes: {len(vigentes)} | Expirados: {len(expirados)}",
        "",
        "## Estado de retenção",
        "",
    ]
    for e in estado:
        linhas.append(f"- {e['doc_id']}: {e['status']} — {e['motivo']}")
    linhas += ["", "## Buscas de exemplo", ""]
    for b in buscas:
        docs = ", ".join(f"{r['doc_id']} x{r['freq']}" for r in b["resultados"]) or "—"
        mot = b["motivo"] or "ok"
        linhas.append(f"- `{b['termo']}` [{b['role']}]: {docs} | {mot}")
    linhas += ["", "## Documentos", ""]
    for m in sorted(metadados, key=lambda x: x["doc_id"]):
        linhas.append(
            f"- {m['doc_id']}: {m['titulo']} {m['ano']} — {m['bytes']} bytes, "
            f"{m['linhas']} linhas, sha {m['hash_sha256'][:8]}…, {m['classe_acesso']}"
        )
    with open(PAINEL_DIR / "resumo.md", "w", encoding="utf-8", newline="") as fh:
        fh.write("\n".join(linhas) + "\n")
    print(f"painel: {n_docs} docs, {n_termos} termos")


if __name__ == "__main__":
    main()
