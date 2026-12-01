"""Índice invertido DE-19 F1: termo -> {doc_id: freq}."""
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CORPUS_DIR = BASE / "corpus"

STOPWORDS = {
    "the",
    "of",
    "and",
    "to",
    "in",
    "a",
    "for",
    "on",
    "by",
    "with",
    "as",
    "at",
    "an",
    "or",
    "is",
    "are",
    "be",
    "it",
    "that",
    "this",
}

TOKEN_RE = re.compile(r"[a-z]+")


def tokenizar(texto):
    return [t for t in TOKEN_RE.findall(texto.lower()) if t not in STOPWORDS]


def construir_indice():
    with open(CORPUS_DIR / "metadados.json", encoding="utf-8", newline="") as fh:
        metadados = json.load(fh)
    indice = {}
    for meta in metadados:
        caminho = BASE / meta["arquivo_fonte"]
        with open(caminho, encoding="utf-8", newline="") as fh:
            texto = fh.read()
        freq = {}
        for tok in tokenizar(texto):
            freq[tok] = freq.get(tok, 0) + 1
        for termo, cont in freq.items():
            indice.setdefault(termo, {})[meta["doc_id"]] = cont
    indice = dict(sorted(indice.items()))
    for termo in indice:
        indice[termo] = dict(sorted(indice[termo].items()))
    with open(CORPUS_DIR / "indice.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(indice, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return indice


if __name__ == "__main__":
    idx = construir_indice()
    print(f"indice com {len(idx)} termos")
