import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from zero_two.agente import ZeroTwo
from zero_two.habilidades import Registro
from zero_two.memoria import Memoria
from zero_two.modelos import OllamaLocal


class TestV02(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.addCleanup(self.pasta.cleanup)
        self.caminho = Path(self.pasta.name) / "notas.db"
        self.agente = ZeroTwo(memoria=Memoria(self.caminho))

    def test_memoria_explicita_e_persistente(self):
        self.agente.responder("oi")
        self.assertFalse(self.caminho.exists())
        self.agente.responder("Guarde PROJÉTO=Engenharia em Java")
        novo = ZeroTwo(memoria=Memoria(self.caminho))
        self.assertEqual(novo.responder("lembrar projeto"), "Engenharia em Java")
        self.assertEqual(novo.responder("memórias"), "projeto")
        novo.responder("esqueça projeto")
        self.assertIn("Não tenho", novo.responder("lembrar projeto"))

    def test_limpeza_confirmada(self):
        self.agente.responder("guarde x=y")
        self.agente.responder("confirmar limpar memória")
        self.assertEqual(self.agente.responder("lembrar x"), "y")
        self.agente.responder("limpar memória")
        self.agente.responder("confirmar limpar memória")
        self.assertIn("Não tenho", self.agente.responder("lembrar x"))

    def test_confirmacao_expira(self):
        self.agente.responder("guarde x=y")
        with patch("zero_two.agente.monotonic", return_value=100):
            self.agente.responder("limpar memória")
        with patch("zero_two.agente.monotonic", return_value=131):
            self.agente.responder("confirmar limpar memória")
        self.assertEqual(self.agente.responder("lembrar x"), "y")

    def test_sql_como_texto(self):
        chave = "x'); drop table notas;--"
        self.agente.responder(f"guarde {chave}=seguro")
        self.assertEqual(self.agente.responder(f"lembrar {chave}"), "seguro")

    def test_modelo_opt_in_e_sem_execucao(self):
        modelo = Mock()
        modelo.responder.return_value = "abra GitHub"
        agente = ZeroTwo(memoria=Memoria(self.caminho), modelo=modelo)
        self.assertIn("não reconheço", agente.responder("converse comigo"))
        modelo.responder.assert_not_called()
        with patch("zero_two.ferramentas.webbrowser.open") as navegador:
            self.assertEqual(agente.responder("ia diga oi"), "abra GitHub")
            navegador.assert_not_called()
        modelo.responder.assert_called_once_with("diga oi")
        self.assertIn("desativada", self.agente.responder("ia oi"))
        modelo.responder.side_effect = OSError()
        self.assertIn("indisponível", agente.responder("ia oi"))
        self.assertEqual(agente.responder("calc 2+2"), "4")

    @patch("zero_two.modelos.http.client.HTTPConnection")
    def test_ollama(self, conexao):
        cliente = conexao.return_value
        resposta = cliente.getresponse.return_value
        resposta.status = 200
        resposta.read.return_value = b'{"response":"oi"}'
        self.assertEqual(OllamaLocal("teste").responder("ola"), "oi")
        conexao.assert_called_once_with("127.0.0.1", 11434, timeout=30)
        cliente.close.assert_called_once()

    def test_registro(self):
        registro = Registro()
        registro.registrar("teste", lambda: "ok")
        self.assertEqual(registro.obter("teste").executar(), "ok")
        with self.assertRaises(ValueError):
            registro.registrar("teste", lambda: "erro")
