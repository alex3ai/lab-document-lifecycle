"""Bateria DE-19 F1 (stdlib unittest)."""
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
SCRIPTS = BASE / "scripts"


def ler_json(rel):
    with open(BASE / rel, encoding="utf-8", newline="") as fh:
        return json.load(fh)


def rodar(script, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPTS / script), *args],
        capture_output=True,
        text=True,
        cwd=str(BASE),
        timeout=60,
    )


class TestDocLifecycle(unittest.TestCase):
    def test_01_ingestao_conta_6_docs(self):
        mets = ler_json("corpus/metadados.json")
        self.assertEqual(len(mets), 6)
        ids = sorted(m["doc_id"] for m in mets)
        self.assertEqual(
            ids,
            [
                "amendment_19_1920",
                "bill_of_rights_1789",
                "constitution_1787",
                "declaration_independence_1776",
                "emancipation_proclamation_1863",
                "monroe_doctrine_1823",
            ],
        )

    def test_02_hashes_integros_por_releitura(self):
        mets = ler_json("corpus/metadados.json")
        hashes = ler_json("corpus/hashes.json")
        for m in mets:
            raw = (BASE / m["arquivo_fonte"]).read_bytes()
            esperado = hashlib.sha256(raw).hexdigest()
            self.assertEqual(m["hash_sha256"], esperado)
            self.assertEqual(hashes[m["doc_id"]], esperado)

    def test_03_indice_contem_termo_real(self):
        idx = ler_json("corpus/indice.json")
        self.assertIn("slaves", idx)
        self.assertIn("emancipation_proclamation_1863", idx["slaves"])
        self.assertEqual(idx["slaves"]["emancipation_proclamation_1863"], 2)

    def test_04_indice_nao_contem_termo_ausente(self):
        idx = ler_json("corpus/indice.json")
        self.assertNotIn("qwertyxyzabc", idx)

    def test_05_busca_autorizada_retorna_doc(self):
        sys.path.insert(0, str(SCRIPTS))
        try:
            import busca

            saida = busca.buscar("slaves", "publico")
            self.assertIsNone(saida["motivo"])
            docs = [r["doc_id"] for r in saida["resultados"]]
            self.assertIn("emancipation_proclamation_1863", docs)
            # ranqueado por freq: primeiro tem maior freq
            freqs = [r["freq"] for r in saida["resultados"]]
            self.assertEqual(freqs, sorted(freqs, reverse=True))
        finally:
            sys.path.remove(str(SCRIPTS))
            sys.modules.pop("busca", None)

    def test_06_busca_publico_no_restrito_negada_sem_conteudo(self):
        sys.path.insert(0, str(SCRIPTS))
        try:
            import busca

            # 'continent' só existe no doc restrito monroe_doctrine_1823
            saida = busca.buscar("continent", "publico")
            self.assertEqual(saida["resultados"], [])
            self.assertIsNotNone(saida["motivo"])
            self.assertIn("acesso negado", saida["motivo"])
            blob = json.dumps(saida, ensure_ascii=False).lower()
            # sem vazar conteúdo: motivo não cita trecho do doc
            self.assertNotIn("russian imperial", blob)
            self.assertNotIn("st. petersburg", blob)
            # arquivista vê o doc
            saida_arq = busca.buscar("continent", "arquivista")
            docs = [r["doc_id"] for r in saida_arq["resultados"]]
            self.assertIn("monroe_doctrine_1823", docs)
        finally:
            sys.path.remove(str(SCRIPTS))
            sys.modules.pop("busca", None)

    def test_07_retencao_expira_simulado_e_preserva_vigente(self):
        estado = ler_json("corpus/estado_retencao.json")
        por_id = {e["doc_id"]: e for e in estado}
        exp = por_id["declaration_independence_1776"]
        vig = por_id["constitution_1787"]
        self.assertEqual(exp["status"], "expirado")
        self.assertIn("1900", exp["motivo"])
        self.assertEqual(vig["status"], "vigente")
        self.assertIn("2100", vig["motivo"])
        # expirado sai da busca pública mas arquivista ainda vê
        sys.path.insert(0, str(SCRIPTS))
        try:
            import busca

            # 'truths' só existe no doc expirado
            pub = busca.buscar("truths", "publico")
            self.assertEqual(pub["resultados"], [])
            arq = busca.buscar("truths", "arquivista")
            self.assertIn(
                "declaration_independence_1776",
                [r["doc_id"] for r in arq["resultados"]],
            )
        finally:
            sys.path.remove(str(SCRIPTS))
            sys.modules.pop("busca", None)

    def test_08_linhagem_fonte_hash_versao(self):
        mets = ler_json("corpus/metadados.json")
        hashes = ler_json("corpus/hashes.json")
        for m in mets:
            self.assertTrue(m["fonte_url"].startswith("https://www.archives.gov/"))
            self.assertEqual(m["hash_sha256"], hashes[m["doc_id"]])
            self.assertEqual(m["versao_pipeline"], "1.0.0-f1")

    def test_09_determinismo_duas_ingestoes_mesmo_sha(self):
        antes = ler_json("corpus/hashes.json")
        proc = rodar("ingest.py")
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        depois = ler_json("corpus/hashes.json")
        self.assertEqual(antes, depois)


if __name__ == "__main__":
    unittest.main()
