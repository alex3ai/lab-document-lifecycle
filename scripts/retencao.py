"""Retenção DE-19 F1: aplica política simulada e gera corpus/estado_retencao.json."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CORPUS_DIR = BASE / "corpus"

ANO_REFERENCIA = 2026
# Política simulada: único dado não-real do exercício.
POLITICA = {
    "declaration_independence_1776": 1900,
    "constitution_1787": 2100,
}


def aplicar_retencao():
    with open(CORPUS_DIR / "metadados.json", encoding="utf-8", newline="") as fh:
        metadados = json.load(fh)
    estado = []
    for meta in sorted(metadados, key=lambda m: m["doc_id"]):
        doc_id = meta["doc_id"]
        limite = POLITICA.get(doc_id)
        if limite is not None and ANO_REFERENCIA > limite:
            status = "expirado"
            motivo = f"documento expirado pela política: reter_ate_ano {limite} < {ANO_REFERENCIA}"
        else:
            status = "vigente"
            if limite is None:
                motivo = "sem expiração definida; vigente"
            else:
                motivo = f"vigente pela política: reter_ate_ano {limite} >= {ANO_REFERENCIA}"
        estado.append(
            {
                "doc_id": doc_id,
                "reter_ate_ano": limite,
                "ano_referencia": ANO_REFERENCIA,
                "status": status,
                "motivo": motivo,
            }
        )
    with open(CORPUS_DIR / "estado_retencao.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(estado, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return estado


if __name__ == "__main__":
    est = aplicar_retencao()
    for e in est:
        print(f"{e['doc_id']}: {e['status']} ({e['motivo']})")
