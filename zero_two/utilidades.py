"""Produtividade local: tarefas, relógios monotônicos e informações do sistema."""
from contextlib import closing
import math
import os
from pathlib import Path
import platform
import re
import shutil
import sqlite3
from threading import RLock
from time import monotonic


class Tarefas:
    def __init__(self, caminho):
        self.caminho = Path(caminho)

    def _conectar(self):
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        conexao = sqlite3.connect(self.caminho, timeout=3)
        try:
            conexao.execute("""CREATE TABLE IF NOT EXISTS tarefas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                concluida INTEGER NOT NULL DEFAULT 0
            )""")
            conexao.commit()
            return conexao
        except Exception:
            conexao.close()
            raise

    def adicionar(self, titulo):
        titulo = titulo.strip()
        if not titulo or len(titulo) > 300:
            raise ValueError("Informe uma tarefa de até 300 caracteres.")
        with closing(self._conectar()) as conexao, conexao:
            cursor = conexao.execute("INSERT INTO tarefas (titulo) VALUES (?)", (titulo,))
            identificador = cursor.lastrowid
        return f"Tarefa {identificador} adicionada: {titulo}"

    def listar(self, concluidas=False):
        with closing(self._conectar()) as conexao:
            linhas = conexao.execute(
                "SELECT id, titulo FROM tarefas WHERE concluida=? ORDER BY id LIMIT 51",
                (int(concluidas),)
            ).fetchall()
        if not linhas:
            return "Nenhuma tarefa concluída." if concluidas else "Nenhuma tarefa pendente."
        texto = "\n".join(f"#{identificador} — {titulo}" for identificador, titulo in linhas[:50])
        return texto + ("\nMais tarefas disponíveis (limite de 50 por consulta)." if len(linhas) > 50 else "")

    def concluir(self, identificador):
        with closing(self._conectar()) as conexao, conexao:
            quantidade = conexao.execute(
                "UPDATE tarefas SET concluida=1 WHERE id=? AND concluida=0", (identificador,)
            ).rowcount
        return f"Tarefa {identificador} concluída." if quantidade else "Tarefa pendente não encontrada."

    def reabrir(self, identificador):
        with closing(self._conectar()) as conexao, conexao:
            quantidade = conexao.execute(
                "UPDATE tarefas SET concluida=0 WHERE id=? AND concluida=1", (identificador,)
            ).rowcount
        return f"Tarefa {identificador} reaberta." if quantidade else "Tarefa concluída não encontrada."


def formatar_tempo(segundos):
    horas, resto = divmod(max(0, int(segundos)), 3600)
    minutos, segundos = divmod(resto, 60)
    return f"{horas:02d}:{minutos:02d}:{segundos:02d}"


class Tempo:
    def __init__(self, relogio=monotonic):
        self.relogio = relogio
        self.trava = RLock()
        self.inicio = None
        self.acumulado = 0
        self.prazo = None

    def cronometro_iniciar(self):
        with self.trava:
            if self.inicio is not None:
                return "Cronômetro já está em execução."
            self.inicio = self.relogio()
            return "Cronômetro iniciado."

    def cronometro_pausar(self):
        with self.trava:
            if self.inicio is None:
                return "Cronômetro já está pausado."
            self.acumulado += self.relogio() - self.inicio
            self.inicio = None
            return "Cronômetro pausado: " + formatar_tempo(self.acumulado)

    def cronometro_zerar(self):
        with self.trava:
            self.inicio = None
            self.acumulado = 0
            return "Cronômetro zerado."

    def cronometro_status(self):
        with self.trava:
            total = self.acumulado
            if self.inicio is not None:
                total += self.relogio() - self.inicio
            return ("Em execução: " if self.inicio is not None else "Pausado: ") + formatar_tempo(total)

    def temporizador_iniciar(self, segundos):
        if type(segundos) is not int or not 1 <= segundos <= 86400:
            return "Escolha uma duração entre 1 segundo e 24 horas."
        with self.trava:
            if self.prazo is not None:
                return "Já existe um temporizador. Cancele o anterior ou aguarde o aviso."
            self.prazo = self.relogio() + segundos
            return "Temporizador iniciado: " + formatar_tempo(segundos)

    def temporizador_status(self):
        with self.trava:
            if self.prazo is None:
                return "Nenhum temporizador ativo."
            return "Restante: " + formatar_tempo(math.ceil(self.prazo - self.relogio()))

    def temporizador_cancelar(self):
        with self.trava:
            self.prazo = None
            return "Temporizador cancelado."

    def aviso(self):
        # A interface consulta periodicamente; o aviso é consumido uma única vez.
        with self.trava:
            if self.prazo is not None and self.relogio() >= self.prazo:
                self.prazo = None
                return "Tempo encerrado!"
            return None


def informacoes_sistema():
    disco = shutil.disk_usage(Path.home())
    return (
        f"Sistema: {platform.system()} {platform.release()}\n"
        f"Arquitetura: {platform.machine() or 'indisponível'}\n"
        f"Processadores lógicos: {os.cpu_count() or 'indisponível'}\n"
        f"Disco da pasta pessoal: {disco.free / 2**30:.1f} GiB livres de {disco.total / 2**30:.1f} GiB"
    )


FIXOS = {
    "tarefas": "tarefas_listar", "listar tarefas": "tarefas_listar",
    "minhas tarefas": "tarefas_listar", "tarefas pendentes": "tarefas_listar",
    "tarefas concluidas": "tarefas_concluidas",
    "cronometro": "cronometro_status", "status cronometro": "cronometro_status",
    "iniciar cronometro": "cronometro_iniciar", "retomar cronometro": "cronometro_iniciar",
    "pausar cronometro": "cronometro_pausar", "zerar cronometro": "cronometro_zerar",
    "temporizador": "temporizador_status", "status temporizador": "temporizador_status",
    "cancelar temporizador": "temporizador_cancelar",
    "sistema": "sistema", "informacoes do computador": "sistema",
    "informacoes do sistema": "sistema",
}


def reconhecer_utilidade(texto, normalizado):
    if normalizado in FIXOS:
        return FIXOS[normalizado], {}
    tarefa = re.fullmatch(r"(?:adicionar tarefa|nova tarefa|criar tarefa)\s+(.+)", texto, re.I)
    if tarefa:
        return "tarefas_adicionar", {"titulo": tarefa.group(1)}
    acao = re.fullmatch(r"(concluir|reabrir) tarefa #?([0-9]{1,18})", normalizado)
    if acao:
        return "tarefas_" + acao.group(1), {"identificador": int(acao.group(2))}
    duracao = re.fullmatch(r"(?:temporizador|timer)(?: de)? ([0-9]{1,6}) (segundos?|minutos?|horas?)", normalizado)
    if duracao:
        valor, unidade = duracao.groups()
        fator = 3600 if unidade.startswith("hora") else 60 if unidade.startswith("minuto") else 1
        return "temporizador_iniciar", {"segundos": int(valor) * fator}
    return None


def registrar_utilidades(registro, tarefas, tempo):
    habilidades = {
        "tarefas_adicionar": tarefas.adicionar, "tarefas_listar": tarefas.listar,
        "tarefas_concluidas": lambda: tarefas.listar(concluidas=True),
        "tarefas_concluir": tarefas.concluir, "tarefas_reabrir": tarefas.reabrir,
        "cronometro_iniciar": tempo.cronometro_iniciar,
        "cronometro_pausar": tempo.cronometro_pausar,
        "cronometro_zerar": tempo.cronometro_zerar,
        "cronometro_status": tempo.cronometro_status,
        "temporizador_iniciar": tempo.temporizador_iniciar,
        "temporizador_cancelar": tempo.temporizador_cancelar,
        "temporizador_status": tempo.temporizador_status,
        "sistema": informacoes_sistema,
    }
    for nome, funcao in habilidades.items():
        registro.registrar(nome, funcao)
