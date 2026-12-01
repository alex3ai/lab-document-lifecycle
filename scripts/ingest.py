"""Ingestão do corpus real DE-19 F1.

Lê corpus_fonte/*.txt e gera corpus/metadados.json + corpus/hashes.json.
Nenhum número é digitado: hashes, bytes e linhas vêm de leitura real.
"""
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FONTE_DIR = BASE / "corpus_fonte"
CORPUS_DIR = BASE / "corpus"

PIPELINE_VERSAO = "1.0.0-f1"
LICENCA = "Domínio público federal EUA — 17 U.S.C. §105 + docs séc. XVIII/XIX"

CATALOGO = [
    {
        "doc_id": "bill_of_rights_1789",
        "titulo": "Bill of Rights 1789",
        "ano": 1789,
        "arquivo_fonte": "corpus_fonte/bill_of_rights_1789.txt",
        "fonte_url": "https://www.archives.gov/founding-docs/bill-of-rights-transcript",
        "classe_acesso": "publico",
    },
    {
        "doc_id": "declaration_independence_1776",
        "titulo": "Declaration of Independence 1776",
        "ano": 1776,
        "arquivo_fonte": "corpus_fonte/declaration_independence_1776.txt",
        "fonte_url": "https://www.archives.gov/founding-docs/declaration-transcript",
        "classe_acesso": "publico",
    },
    {
        "doc_id": "emancipation_proclamation_1863",
        "titulo": "Emancipation Proclamation 1863",
        "ano": 1863,
        "arquivo_fonte": "corpus_fonte/emancipation_proclamation_1863.txt",
        "fonte_url": "https://www.archives.gov/exhibits/featured-documents/emancipation-proclamation",
        "classe_acesso": "publico",
    },
    {
        "doc_id": "amendment_19_1920",
        "titulo": "19th Amendment 1920",
        "ano": 1920,
        "arquivo_fonte": "corpus_fonte/amendment_19_1920.txt",
        "fonte_url": "https://www.archives.gov/exhibits/featured-documents/19th-amendment",
        "classe_acesso": "publico",
    },
    {
        "doc_id": "constitution_1787",
        "titulo": "Constitution 1787",
        "ano": 1787,
        "arquivo_fonte": "corpus_fonte/constitution_1787.txt",
        "fonte_url": "https://www.archives.gov/founding-docs/constitution-transcript",
        "classe_acesso": "publico",
    },
    {
        "doc_id": "monroe_doctrine_1823",
        "titulo": "Monroe Doctrine 1823",
        "ano": 1823,
        "arquivo_fonte": "corpus_fonte/monroe_doctrine_1823.txt",
        "fonte_url": "https://www.archives.gov/exhibits/american-originals/monroe-doctrine",
        "classe_acesso": "restrito",
    },
]


def ingerir():
    metadados = []
    hashes = {}
    for item in CATALOGO:
        caminho = BASE / item["arquivo_fonte"]
        raw = caminho.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        with open(caminho, encoding="utf-8", newline="") as fh:
            texto = fh.read()
        n_bytes = len(raw)
        n_linhas = len(texto.splitlines())
        hashes[item["doc_id"]] = digest
        metadados.append(
            {
                "doc_id": item["doc_id"],
                "titulo": item["titulo"],
                "ano": item["ano"],
                "arquivo_fonte": item["arquivo_fonte"],
                "fonte_url": item["fonte_url"],
                "licenca": LICENCA,
                "hash_sha256": digest,
                "bytes": n_bytes,
                "linhas": n_linhas,
                "classe_acesso": item["classe_acesso"],
                "versao_pipeline": PIPELINE_VERSAO,
            }
        )
    metadados.sort(key=lambda d: d["doc_id"])
    hashes = dict(sorted(hashes.items()))
    CORPUS_DIR.mkdir(parents=True, exist_ok=True)
    with open(CORPUS_DIR / "metadados.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(metadados, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    with open(CORPUS_DIR / "hashes.json", "w", encoding="utf-8", newline="") as fh:
        json.dump(hashes, fh, indent=2, sort_keys=True, ensure_ascii=False)
        fh.write("\n")
    return metadados, hashes


if __name__ == "__main__":
    mets, hsh = ingerir()
    print(f"ingeridos {len(mets)} documentos")
    for m in mets:
        print(f"{m['doc_id']}: sha256={m['hash_sha256']} bytes={m['bytes']} linhas={m['linhas']}")
