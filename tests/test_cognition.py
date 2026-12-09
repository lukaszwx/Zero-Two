import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from zero_two.agente import ZeroTwo
from zero_two.intencoes import reconhecer
from zero_two.memoria import Memoria


class TestCognition(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.agente = ZeroTwo(memoria=Memoria(Path(pasta.name) / "notas.db"))

    def test_perguntas(self):
        for frase in ("Quanto é 2+2?", "quanto dá (3+2)*4?", "qual é o resultado de 9/3?"):
            with self.subTest(frase=frase):
                self.assertEqual(reconhecer(frase)[0], "calcular")
        self.assertEqual(self.agente.responder("Zero Two, quanto é 2+2?"), "4")
        self.assertEqual(reconhecer("qual é a data de hoje?"), ("data", {}))
        self.assertEqual(reconhecer("quais são suas habilidades?"), ("ajuda", {}))

    def test_argumentos(self):
        self.assertEqual(reconhecer("Por favor, procure sobre Ciência de Dados"),
                         ("pesquisar", {"consulta": "Ciência de Dados"}))
        self.assertEqual(reconhecer("Você pode abrir o GitHub?"),
                         ("abrir", {"alvo": "github"}))
        self.agente.responder("Anote que projeto é Caju: Engenharia")
        self.assertEqual(self.agente.responder("O que você lembra sobre projeto?"),
                         "Caju: Engenharia")

    @patch("zero_two.ferramentas.webbrowser.open", return_value=True)
    def test_sugestao_confirmada(self, navegador):
        resposta = self.agente.responder("abra githb")
        self.assertIn("github", resposta)
        navegador.assert_not_called()
        self.agente.responder("confirmar atalho")
        navegador.assert_called_once_with("https://github.com/")
        self.agente.responder("confirmar atalho")
        navegador.assert_called_once()

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_cancelamento(self, navegador):
        self.agente.responder("abra githb")
        self.agente.responder("cancelar")
        self.agente.responder("confirmar atalho")
        navegador.assert_not_called()
        self.agente.responder("abra githb")
        self.agente.responder("hora")
        self.agente.responder("confirmar atalho")
        navegador.assert_not_called()

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_expiracao(self, navegador):
        with patch("zero_two.agente.monotonic", return_value=100):
            self.agente.responder("abra githb")
        with patch("zero_two.agente.monotonic", return_value=131):
            self.agente.responder("confirmar atalho")
        navegador.assert_not_called()

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_nao_executar_frases_vagas(self, navegador):
        for frase in ("não abra Google", "não pode abrir GitHub",
                      "ele disse abra Google", "se abrir Google", "abra file:///etc/passwd",
                      "abra Google e YouTube", "githb", "por favor, não abra Google"):
            self.agente.responder(frase)
        navegador.assert_not_called()
