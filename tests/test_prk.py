"""Bateria DE-19 F3 precision/recall@k (stdlib unittest)."""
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


def rodar_avaliar():
    return subprocess.run(
        [sys.executable, str(SCRIPTS / "avaliar_prk.py")],
        capture_output=True,
        text=True,
        cwd=str(BASE),
        timeout=60,
    )


def media_por(prk, role, k):
    for m in prk["medias"]:
        if m["role"] == role and m["k"] == k:
            return m
    raise AssertionError(f"media ausente {role} k={k}")


class TestPRK(unittest.TestCase):
    def test_01_gabarito_tem_6_queries_com_relevantes(self):
        gab = ler_json("painel/gabarito_prk.json")
        self.assertIn("queries", gab)
        self.assertEqual(len(gab["queries"]), 6)
        termos = [q["termo"] for q in gab["queries"]]
        for ancora in ("slaves", "continent", "truths"):
            self.assertIn(ancora, termos)
        for q in gab["queries"]:
            self.assertTrue(q["relevantes"], msg=q["termo"])
        # relevancia deriva do indice real
        idx = ler_json("corpus/indice.json")
        for q in gab["queries"]:
            esperado = sorted(idx.get(q["termo"], {}).keys())
            self.assertEqual(sorted(q["relevantes"]), esperado, msg=q["termo"])
        self.assertIn("metodo", gab)

    def test_02_celula_conferida_por_recomputacao_independente(self):
        prk = ler_json("painel/prk.json")
        idx = ler_json("corpus/indice.json")
        sys.path.insert(0, str(SCRIPTS))
        try:
            import busca

            # escolhe 1 celula multi-relevante: people x arquivista x k=3
            alvo = None
            for c in prk["tabela"]:
                if c["termo"] == "people" and c["role"] == "arquivista" and c["k"] == 3:
                    alvo = c
            self.assertIsNotNone(alvo)
            saida = busca.buscar("people", "arquivista")
            ordenados = sorted(saida["resultados"], key=lambda r: (-r["freq"], r["doc_id"]))
            retornados = [r["doc_id"] for r in ordenados]
            topk = retornados[:3]
            rel = set(idx["people"].keys())
            hits = len([d for d in topk if d in rel])
            self.assertEqual(alvo["hits_topk"], hits)
            self.assertAlmostEqual(alvo["precision_at_k"], hits / 3)
            self.assertAlmostEqual(alvo["recall_at_k"], hits / len(rel))
            self.assertEqual(alvo["retornados"], retornados)
        finally:
            sys.path.remove(str(SCRIPTS))
            sys.modules.pop("busca", None)

    def test_03_thresholds_arquivista_p1_r5_iguais_a_1(self):
        prk = ler_json("painel/prk.json")
        m_p1 = media_por(prk, "arquivista", 1)
        m_r5 = media_por(prk, "arquivista", 5)
        self.assertEqual(m_p1["media_precisao"], 1.00)
        self.assertEqual(m_r5["media_recall"], 1.00)
        # sem_resultados nunca para arquivista (indice exato recupera tudo)
        for c in prk["tabela"]:
            if c["role"] == "arquivista":
                self.assertFalse(c["sem_resultados"], msg=c)
                self.assertIsNotNone(c["precision_at_k"], msg=c)

    def test_04_thresholds_publico_p1_e_r5(self):
        prk = ler_json("painel/prk.json")
        m_p1 = media_por(prk, "publico", 1)
        m_r5 = media_por(prk, "publico", 5)
        # P@1 sobre avaliadas (exclui null)
        self.assertEqual(m_p1["media_precisao"], 1.00)
        self.assertLess(m_p1["n_avaliadas"], m_p1["n_total"])
        self.assertGreaterEqual(m_r5["media_recall"], 0.50)
        # caso especial honesto: vazio -> P null, R 0.0
        vazios = [c for c in prk["tabela"] if c["sem_resultados"]]
        self.assertTrue(vazios)
        for c in vazios:
            self.assertIsNone(c["precision_at_k"], msg=c)
            self.assertEqual(c["recall_at_k"], 0.0, msg=c)
            self.assertEqual(c["retornados"], [], msg=c)

    def test_05_determinismo_duas_avaliacoes_mesmo_prk(self):
        antes_raw = (BASE / "painel" / "prk.json").read_bytes()
        antes_hash = hashlib.sha256(antes_raw).hexdigest()
        proc = rodar_avaliar()
        self.assertEqual(proc.returncode, 0, msg=proc.stderr)
        depois_raw = (BASE / "painel" / "prk.json").read_bytes()
        depois_hash = hashlib.sha256(depois_raw).hexdigest()
        self.assertEqual(antes_hash, depois_hash)

    def test_06_medias_tem_denominador_explicito(self):
        prk = ler_json("painel/prk.json")
        for m in prk["medias"]:
            self.assertIn("n_avaliadas", m)
            self.assertIn("n_total", m)
            self.assertEqual(m["n_total"], 6)
            if m["role"] == "publico":
                # 2 queries sem resultado (continent, truths)
                self.assertEqual(m["n_avaliadas"], 4)
            else:
                self.assertEqual(m["n_avaliadas"], 6)


if __name__ == "__main__":
    unittest.main()
