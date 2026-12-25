"""Testes — rode com: python3 -m unittest -v"""

import unittest

from elementos import ELEMENTOS
from tabela import buscar, contar_atomos, massa_molar, por_categoria


class TestElementos(unittest.TestCase):
    def test_tem_118(self):
        self.assertEqual(len(ELEMENTOS), 118)
        self.assertEqual([e.numero for e in ELEMENTOS], list(range(1, 119)))

    def test_busca(self):
        self.assertEqual(buscar("Fe").nome, "Ferro")
        self.assertEqual(buscar("ferro").simbolo, "Fe")
        self.assertEqual(buscar("oxigenio").simbolo, "O")  # sem acento vai
        self.assertEqual(buscar("26").simbolo, "Fe")
        self.assertIsNone(buscar("vibranium"))

    def test_categoria(self):
        halogenios = {e.simbolo for e in por_categoria("halogênio")}
        self.assertTrue({"F", "Cl", "Br", "I"} <= halogenios)


class TestFormula(unittest.TestCase):
    def test_contagem_simples(self):
        self.assertEqual(dict(contar_atomos("H2O")), {"H": 2, "O": 1})
        self.assertEqual(
            dict(contar_atomos("C6H12O6")), {"C": 6, "H": 12, "O": 6}
        )

    def test_parenteses_e_hidrato(self):
        self.assertEqual(
            dict(contar_atomos("Ca(OH)2")), {"Ca": 1, "O": 2, "H": 2}
        )
        self.assertEqual(
            dict(contar_atomos("Fe2(SO4)3")), {"Fe": 2, "S": 3, "O": 12}
        )
        self.assertEqual(
            dict(contar_atomos("CuSO4.5H2O")),
            {"Cu": 1, "S": 1, "O": 9, "H": 10},
        )

    def test_massa_molar_conhecida(self):
        self.assertAlmostEqual(massa_molar("H2O"), 18.015, places=2)
        self.assertAlmostEqual(massa_molar("CO2"), 44.01, places=2)
        self.assertAlmostEqual(massa_molar("C6H12O6"), 180.16, places=1)
        self.assertAlmostEqual(massa_molar("NaCl"), 58.44, places=2)

    def test_formula_invalida(self):
        for formula in ["", "Xx2", "H2O)", "(H2O", "2H", "H2O!"]:
            with self.subTest(formula=formula):
                with self.assertRaises(ValueError):
                    contar_atomos(formula)


if __name__ == "__main__":
    unittest.main()
