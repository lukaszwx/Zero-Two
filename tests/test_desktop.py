"""Smoke test de widgets e fluxo de comandos, quando há display disponível."""
import time
import unittest
from unittest.mock import Mock, patch


class TestDesktop(unittest.TestCase):
    def setUp(self):
        try:
            import tkinter as tk
            self.janela = tk.Tk()
        except (ImportError, RuntimeError) as erro:
            self.skipTest(str(erro))
        except Exception as erro:
            if erro.__class__.__name__ == "TclError":
                self.skipTest(str(erro))
            raise
        from zero_two.desktop import Desktop
        self.agente = Mock()
        self.agente.modelo = None
        from zero_two.utilidades import Tempo
        self.agente.tempo = Tempo()
        self.agente.responder.return_value = "4"
        self.app = Desktop(self.janela, self.agente, "modelo-teste")
        self.addCleanup(self.app.fechar)

    def esperar(self):
        limite = time.monotonic() + 4
        while self.app.ocupado and time.monotonic() < limite:
            self.janela.update()
            time.sleep(0.02)
        self.assertFalse(self.app.ocupado)

    def test_fluxo(self):
        self.app.rascunho("calc 2+2")
        self.agente.responder.assert_not_called()
        self.app.executar()
        self.esperar()
        self.agente.responder.assert_called_once_with("calc 2+2")
        self.assertIn("4", self.app.conversa.get("1.0", "end"))
        self.app.limpar_tela()
        self.assertNotIn("calc 2+2", self.app.conversa.get("1.0", "end"))
        self.app.mostrar_privacidade()
        self.assertEqual(self.app.entrada.get(), "memórias")
        self.agente.responder.assert_called_once()
        self.app.alternar_menu()
        self.assertFalse(self.app.menu_visivel)

    @patch("zero_two.desktop.ouvir", return_value="abra GitHub")
    def test_microfone_e_rascunho(self, ouvir):
        self.app.executar(microfone=True)
        self.esperar()
        ouvir.assert_called_once_with("modelo-teste")
        self.assertEqual(self.app.entrada.get(), "abra GitHub")
        self.agente.responder.assert_not_called()
