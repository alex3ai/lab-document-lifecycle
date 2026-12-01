"""Busca com autorização DE-19 F1.

buscar(termo, role) -> {"resultados": [{"doc_id", "freq"}], "motivo": str|None}
"""
import argparse
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
CORPUS_DIR = BASE / "corpus"

TOKEN_RE = re.compile(r"[a-z]+")
ROLES_VALIDOS = ("publico", "arquivista")


def normalizar_termo(termo):
    formas = TOKEN_RE.findall((termo or "").lower())
    return formas[0] if formas else ""


def carregar():
    with open(CORPUS_DIR / "metadados.json", encoding="utf-8", newline="") as fh:
        metadados = json.load(fh)
    with open(CORPUS_DIR / "indice.json", encoding="utf-8", newline="") as fh:
        indice = json.load(fh)
    try:
        with open(CORPUS_DIR / "estado_retencao.json", encoding="utf-8", newline="") as fh:
            ret = json.load(fh)
        expirados = {r["doc_id"] for r in ret if r.get("status") == "expirado"}
    except FileNotFoundError:
        expirados = set()
    visiveis_por_doc = {m["doc_id"]: m["classe_acesso"] for m in metadados}
    return metadados, indice, expirados, visiveis_por_doc


def buscar(termo, role="publico"):
    if role not in ROLES_VALIDOS:
        return {"resultados": [], "motivo": f"role inválida: {role!r}; roles válidos: publico, arquivista"}
    norma = normalizar_termo(termo)
    if not norma:
        return {"resultados": [], "motivo": "termo vazio após normalização"}
    _mets, indice, expirados, classes = carregar()
    postagem = indice.get(norma)
    if not postagem:
        return {"resultados": [], "motivo": "termo não encontrado no índice"}
    resultados = []
    bloqueados = 0
    for doc_id in sorted(postagem, key=lambda d: (-postagem[d], d)):
        if role == "publico":
            if classes.get(doc_id) != "publico":
                bloqueados += postagem[doc_id]
                continue
            if doc_id in expirados:
                bloqueados += postagem[doc_id]
                continue
        resultados.append({"doc_id": doc_id, "freq": postagem[doc_id]})
    if not resultados:
        return {
            "resultados": [],
            "motivo": (
                f"acesso negado para role publico: {bloqueados} ocorrência(s) "
                "em documento(s) restrito(s) ou expirado(s); conteúdo omitido"
                if role == "publico"
                else "nenhum documento visível contém o termo"
            ),
        }
    return {"resultados": resultados, "motivo": None}


def main():
    ap = argparse.ArgumentParser(description="Busca documental DE-19 F1")
    ap.add_argument("termo", help="termo de busca")
    ap.add_argument("--role", default="publico", choices=list(ROLES_VALIDOS))
    args = ap.parse_args()
    saida = buscar(args.termo, args.role)
    print(json.dumps(saida, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
