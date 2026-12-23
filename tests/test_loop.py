import unittest
from unittest.mock import patch
from collections import Counter

from comparar import comparar, ler
from loop_ai7 import ROOT, medir

CASO = dict(manter=["R$ 48"], retirar=["Ademais"])
SAIDA = """## 1. Auditoria
| AI-7 | Ademais | redundante |
## 2. Reescrita
Custa R$ 48.
## 3. O que mudou
Cortei Ademais e preservei R$ 48.
## 4. Segunda passada
Revisto.
"""


class Teste(unittest.TestCase):
    def test_reproduzir_historico(self):
        pasta = ROOT / "historico" / "ai7"
        _, base = ler(pasta / "base.jsonl")
        _, nova = ler(pasta / "candidata.jsonl")
        self.assertEqual(sum(base.values()), 21)
        self.assertEqual(sum(nova.values()), 24)
        self.assertFalse(base - nova)

    def test_id_na_tabela(self):
        self.assertEqual(medir(CASO, SAIDA), [])
        self.assertIn("faltou AI-7", medir(CASO, SAIDA.replace("| AI-7", "| AI-1") + "AI-7"))

    def test_secao_precisa_conter_fato(self):
        self.assertIn("perdeu R$ 48", medir(CASO, SAIDA.replace("Custa R$ 48.", "Custa mais.")))
        self.assertIn("sobrou Ademais", medir(CASO, SAIDA.replace("Custa", "Ademais, custa")))

    def test_contra(self):
        self.assertIn("falso positivo AI-7", medir(dict(manter=["48"], retirar=[]), SAIDA))

    def test_incompleto(self):
        self.assertEqual(medir(CASO, None), ["infra"])
        self.assertEqual(medir(CASO, SAIDA.replace("## 3.", "")), ["formato"])

    @patch("comparar.ler")
    @patch("builtins.print")
    def test_ganho_global_nao_compensa_perda(self, _print, ler):
        meta = dict(modelo="x", runner="a", casos="b", n=3)
        ler.side_effect = [(meta, Counter(a=1, b=3)), (meta, Counter(a=3, b=2))]
        self.assertEqual(comparar("a", "b"), 1)


if __name__ == "__main__":
    unittest.main()
