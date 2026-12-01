"""Avaliacao precision/recall@k DE-19 F3 (stdlib)."""
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE / "scripts"))
from busca import buscar  # noqa: E402

ROLES = ("arquivista", "publico")
KS = (1, 3, 5)


def main():
    with open(BASE / "painel" / "gabarito_prk.json", encoding="utf-8", newline="") as fh:
        gabarito = json.load(fh)
    tabela = []
    for q in gabarito["queries"]:
        termo = q["termo"]
        relevantes = q["relevantes"]
        rel_set = set(relevantes)
        total = len(relevantes)
        for role in ROLES:
            saida = buscar(termo, role)
            # ordena por freq desc, desempate doc_id (igual a busca.py)
            ordenados = sorted(saida["resultados"], key=lambda r: (-r["freq"], r["doc_id"]))
            retornados = [r["doc_id"] for r in ordenados]
            sem = len(retornados) == 0
            for k in KS:
                topk = retornados[:k]
                hits = len([d for d in topk if d in rel_set])
                if sem:
                    p = None
                    r = 0.0
                else:
                    p = hits / k
                    r = hits / total if total else 0.0
                tabela.append(
                    {
                        "termo": termo,
                        "role": role,
                        "k": k,
                        "relevantes": relevantes,
                        "total_relevantes": total,
                        "retornados": retornados,
                        "topk": topk,
                        "hits_topk": hits,
                        "precision_at_k": p,
                        "recall_at_k": r,
                        "sem_resultados": sem,
                    }
                )
    medias = []
    for role in ROLES:
        for k in KS:
            cel = [c for c in tabela if c["role"] == role and c["k"] == k]
            precs = [c["precision_at_k"] for c in cel if c["precision_at_k"] is not None]
            recs = [c["recall_at_k"] for c in cel]
            media_p = sum(precs) / len(precs) if precs else None
            media_r = sum(recs) / len(recs) if recs else 0.0
            medias.append(
                {
                    "role": role,
                    "k": k,
                    "media_precisao": media_p,
                    "media_recall": media_r,
                    "n_avaliadas": len(precs),
                    "n_total": len(cel),
                }
            )
    saida = {
        "tabela": tabela,
        "medias": medias,
        "roles": list(ROLES),
        "ks": list(KS),
        "metodo": "buscar(termo, role) ordenado por freq desc; P@k=hits/k, R@k=hits/total; vazio->sem_resultados true, P null, R 0.0; medias por (role,k) com precisao excluindo null (n_avaliadas explicito).",
    }
    with open(BASE / "painel" / "prk.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(saida, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    print(f"prk: {len(tabela)} celulas, {len(medias)} medias")


if __name__ == "__main__":
    main()
