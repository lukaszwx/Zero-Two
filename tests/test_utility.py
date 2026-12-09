import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zero_two.agente import ZeroTwo
from zero_two.memoria import Memoria
from zero_two.intencoes import reconhecer
from zero_two.utilidades import Tempo, formatar_tempo


class TestUtility(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.memoria = Memoria(Path(pasta.name) / "dados.db")
        self.agente = ZeroTwo(memoria=self.memoria)
        self.agora = 100.0
        self.agente.tempo.relogio = lambda: self.agora

    def test_tarefas_persistentes(self):
        self.assertIn("Tarefa 1", self.agente.responder("adicionar tarefa Revisar Álgebra"))
        novo = ZeroTwo(memoria=self.memoria)
        self.assertIn("Revisar Álgebra", novo.responder("tarefas"))
        self.assertIn("concluída", novo.responder("concluir tarefa 1"))
        self.assertIn("Nenhuma", novo.responder("tarefas"))
        self.assertIn("#1", novo.responder("tarefas concluídas"))
        self.assertIn("reaberta", novo.responder("reabrir tarefa 1"))
        self.assertIn("#1", novo.responder("tarefas"))

    def test_separacao_notas(self):
        self.agente.responder("adicionar tarefa Teste")
        self.agente.responder("guarde nota=valor")
        self.agente.responder("limpar memória")
        self.agente.responder("confirmar limpar memória")
        self.assertIn("Teste", self.agente.responder("tarefas"))
        self.assertIn("Não tenho", self.agente.responder("lembrar nota"))

    def test_cronometro(self):
        self.agente.responder("iniciar cronômetro")
        self.agora += 7
        self.assertIn("00:00:07", self.agente.responder("pausar cronômetro"))
        self.agora += 10
        self.agente.responder("retomar cronômetro")
        self.agora += 3
        self.assertIn("00:00:10", self.agente.responder("cronômetro"))
        self.agente.responder("zerar cronômetro")
        self.assertIn("00:00:00", self.agente.responder("cronômetro"))

    def test_temporizador(self):
        self.assertIn("00:02:00", self.agente.responder("temporizador 2 minutos"))
        self.assertIn("Já existe", self.agente.responder("temporizador 1 segundo"))
        self.agora += 119.5
        self.assertIn("00:00:01", self.agente.responder("temporizador"))
        self.assertIsNone(self.agente.tempo.aviso())
        self.agora += 0.5
        self.assertEqual(self.agente.tempo.aviso(), "Tempo encerrado!")
        self.assertIsNone(self.agente.tempo.aviso())

    def test_limites_cancelamento(self):
        self.assertIn("24 horas", self.agente.responder("temporizador 25 horas"))
        self.assertIn("24 horas", self.agente.responder("temporizador 0 segundos"))
        self.agente.responder("temporizador 1 segundo")
        self.agente.responder("cancelar temporizador")
        self.agora += 2
        self.assertIsNone(self.agente.tempo.aviso())
        self.assertEqual(reconhecer("não adicionar tarefa Teste")[0], "desconhecida")
        self.assertEqual(formatar_tempo(3661), "01:01:01")

    def test_sistema(self):
        resposta = self.agente.responder("informações do computador")
        self.assertIn("Sistema:", resposta)
        self.assertIn("GiB", resposta)
