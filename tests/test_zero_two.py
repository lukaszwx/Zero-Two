import unittest
from unittest.mock import patch
from zero_two.agente import ZeroTwo
from zero_two.intencoes import reconhecer
from zero_two.matematica import calcular


class TestZeroTwo(unittest.TestCase):
    def test_intencoes(self):
        self.assertEqual(reconhecer("  QUE HORAS SÃO? "), ("hora", {}))
        self.assertEqual(reconhecer("Abra o GitHub"), ("abrir", {"alvo": "github"}))
        self.assertEqual(reconhecer("pesquise Ciência de Dados"),
                         ("pesquisar", {"consulta": "Ciência de Dados"}))

    def test_matematica(self):
        for expr, esperado in [("(2+3)*4", 20), ("2**8", 256),
                               ("5!", 120), ("1,5+2", 3.5), ("-2", -2),
                               ("9//2", 4), ("9%2", 1)]:
            with self.subTest(expr=expr):
                self.assertEqual(calcular(expr), esperado)

    def test_rejeicoes(self):
        for expr in ["__import__('os')", "2**100000", "1000!", "1/0",
                     "True", "1e999", "1+abc", "2**0.5j"]:
            with self.subTest(expr=expr), self.assertRaises(
                    (ValueError, SyntaxError, ArithmeticError, TypeError)):
                calcular(expr)

    def test_agente(self):
        agente = ZeroTwo()
        self.assertEqual(agente.responder("calc 2+2"), "4")
        self.assertIn("não reconheço", agente.responder("texto sem comando"))
        self.assertIn("Não consegui", agente.responder("calc 1/0"))

    @patch("zero_two.ferramentas.webbrowser.open", return_value=True)
    def test_navegador(self, abrir):
        agente = ZeroTwo()
        agente.responder("abra GitHub")
        abrir.assert_called_once_with("https://github.com/")
        abrir.reset_mock()
        agente.responder("pesquise C++")
        abrir.assert_called_once_with("https://www.google.com/search?q=C%2B%2B")
        abrir.reset_mock()
        agente.responder("abra file:///etc/passwd")
        abrir.assert_not_called()
        agente.responder("não abra Google")
        abrir.assert_not_called()

    @patch("zero_two.ferramentas.subprocess.Popen")
    @patch("zero_two.ferramentas.sys.platform", "win32")
    def test_aplicativos(self, processo):
        agente = ZeroTwo()
        agente.responder("abra calculadora")
        processo.assert_called_once_with(["calc.exe"], shell=False)
        processo.reset_mock()
        agente.responder("abra powershell")
        processo.assert_not_called()


if __name__ == "__main__":
    unittest.main()
