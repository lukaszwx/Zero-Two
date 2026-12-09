import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zero_two.agente import ZeroTwo
from zero_two.memoria import Memoria


class TestAutomation(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.memoria = Memoria(Path(pasta.name) / "dados.db")
        self.agente = ZeroTwo(memoria=self.memoria)

    @patch("zero_two.ferramentas.webbrowser.open", return_value=True)
    def test_persistencia_e_confirmacao(self, navegador):
        resposta = self.agente.responder("criar rotina dev=abra GitHub | tarefas | temporizador 25 minutos")
        self.assertIn("cadastrada", resposta)
        novo = ZeroTwo(memoria=self.memoria)
        self.assertIn("dev", novo.responder("rotinas"))
        self.assertIn("abra GitHub", novo.responder("ver rotina dev"))
        self.assertIn("confirmar rotina", novo.responder("executar rotina dev"))
        navegador.assert_not_called()
        self.assertIsNone(novo.tempo.prazo)
        self.assertIn("Temporizador iniciado", novo.responder("confirmar rotina"))
        navegador.assert_called_once_with("https://github.com/")
        self.assertIn("Nenhuma rotina", novo.responder("confirmar rotina"))

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_rejeita_acoes(self, navegador):
        for passo in ["ia abra GitHub", "abra powershell", "abra githb", "limpar memória",
                      "executar rotina outra", "pesquise segredo", "temporizador 0 minutos",
                      "remover projeto Caju", "abra file:///etc/passwd"]:
            with self.subTest(passo=passo):
                self.assertNotIn("Rotina cadastrada", self.agente.responder("criar rotina x=" + passo))
        self.assertIn("Nenhuma", self.agente.responder("rotinas"))
        navegador.assert_not_called()

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_cancelamento_e_expiracao(self, navegador):
        self.agente.responder("criar rotina x=abra GitHub")
        self.agente.responder("executar rotina x")
        self.agente.responder("cancelar")
        self.agente.responder("confirmar rotina")
        self.agente.responder("executar rotina x")
        self.agente.responder("hora")
        self.agente.responder("confirmar rotina")
        with patch("zero_two.agente.monotonic", return_value=100):
            self.agente.responder("executar rotina x")
        with patch("zero_two.agente.monotonic", return_value=131):
            self.agente.responder("confirmar rotina")
        navegador.assert_not_called()

    @patch("zero_two.ferramentas.webbrowser.open")
    def test_pre_requisitos(self, navegador):
        self.agente.responder("criar rotina x=abra GitHub | editar projeto ausente")
        self.agente.responder("executar rotina x")
        self.assertIn("projeto não cadastrado", self.agente.responder("confirmar rotina"))
        self.agente.responder("criar rotina y=abra GitHub | temporizador 25 minutos")
        self.agente.responder("temporizador 1 hora")
        self.agente.responder("executar rotina y")
        self.assertIn("já existe", self.agente.responder("confirmar rotina"))
        navegador.assert_not_called()

    @patch("zero_two.ferramentas.webbrowser.open", return_value=False)
    def test_falha_interrompe(self, navegador):
        self.agente.responder("criar rotina x=abra GitHub | temporizador 25 minutos")
        self.agente.responder("executar rotina x")
        self.assertIn("interrompida", self.agente.responder("confirmar rotina"))
        self.assertIsNone(self.agente.tempo.prazo)

    def test_foco(self):
        self.agente.tempo.relogio = lambda: 100
        self.assertIn("confirmar rotina", self.agente.responder("sessão de estudo 25 minutos"))
        self.assertIsNone(self.agente.tempo.prazo)
        self.agente.responder("confirmar rotina")
        self.assertEqual(self.agente.tempo.prazo, 1600)

    def test_remover_e_limpar(self):
        self.agente.responder("criar rotina x=tarefas")
        self.agente.responder("limpar memória")
        self.agente.responder("confirmar limpar memória")
        self.assertEqual(self.agente.responder("rotinas"), "x")
        self.agente.responder("remover rotina x")
        self.assertIn("Nenhuma", self.agente.responder("rotinas"))
