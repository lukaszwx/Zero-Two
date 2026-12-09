"""Núcleo local independente de interface e modelo."""
import sqlite3
from difflib import get_close_matches
from http.client import HTTPException
from time import monotonic
from . import __version__
from .intencoes import reconhecer, ALVOS
from .ferramentas import FERRAMENTAS
from .habilidades import Registro
from .memoria import Memoria
from .utilidades import Tarefas, Tempo, registrar_utilidades
from .workspace import Workspace, registrar_workspace
from .automacao import Rotinas, validar_passos, descrever, executar_passos


class ZeroTwo:
    def __init__(self, memoria=None, modelo=None):
        self.memoria = memoria if memoria is not None else Memoria()
        self.modelo = modelo
        self.registro = Registro()
        self.tarefas = Tarefas(self.memoria.caminho)
        self.tempo = Tempo()
        registrar_utilidades(self.registro, self.tarefas, self.tempo)
        self.workspace = Workspace(self.memoria.caminho)
        registrar_workspace(self.registro, self.workspace)
        self.rotinas = Rotinas(self.memoria.caminho, reconhecer)
        self._rotina_pendente = None
        self._rotina_ate = 0
        self.registro.registrar("rotinas_cadastrar", self.rotinas.cadastrar)
        self.registro.registrar("rotinas_listar", self.rotinas.listar)
        self.registro.registrar("rotinas_remover", self.rotinas.remover)
        self._confirmacao_ate = 0
        self._atalho_pendente = None
        self._atalho_ate = 0
        for nome, ferramenta in FERRAMENTAS.items():
            self.registro.registrar(nome, ferramenta)
        self.registro.registrar("guardar", self.memoria.guardar)
        self.registro.registrar("lembrar", self.memoria.lembrar)
        self.registro.registrar("listar", self.memoria.listar)
        self.registro.registrar("esquecer", self.memoria.esquecer)

    def responder(self, texto):
        if not isinstance(texto, str) or len(texto) > 1000:
            self._rotina_pendente = None
            self._atalho_pendente = None
            self._confirmacao_ate = 0
            return "Informe um comando de até 1000 caracteres."
        intencao, argumentos = reconhecer(texto)
        try:
            if intencao == "rotina_confirmar":
                pendente = self._rotina_pendente
                self._rotina_pendente = None
                self._atalho_pendente = None
                self._confirmacao_ate = 0
                if pendente is None or self._rotina_ate <= monotonic():
                    return "Nenhuma rotina aguardando confirmação."
                return executar_passos(pendente, self.registro, self.workspace, self.tempo)
            self._rotina_pendente = None
            if intencao == "confirmar_atalho":
                alvo = self._atalho_pendente
                self._atalho_pendente = None
                self._confirmacao_ate = 0
                if alvo is None or self._atalho_ate <= monotonic():
                    return "Nenhum atalho aguardando confirmação."
                return self.registro.obter("abrir").executar(alvo=alvo)
            self._atalho_pendente = None
            if intencao == "cancelar":
                self._confirmacao_ate = 0
                return "Operação pendente cancelada."
            if intencao == "confirmar_limpar":
                if self._confirmacao_ate <= monotonic():
                    return "Digite limpar memória primeiro."
                self._confirmacao_ate = 0
                return self.memoria.limpar()
            self._confirmacao_ate = 0
            if intencao == "limpar":
                self._confirmacao_ate = monotonic() + 30
                return "Isso remove todas as notas. Digite confirmar limpar memória em até 30 segundos."
            if intencao in ("rotinas_executar", "rotinas_ver", "rotina_sessao"):
                if intencao == "rotina_sessao":
                    minutos = argumentos["minutos"]
                    if not 1 <= minutos <= 1440:
                        return "Escolha entre 1 e 1440 minutos."
                    nome = "Sessão de " + argumentos["tipo"]
                    passos = validar_passos(["tarefas", f"temporizador {minutos} minutos"], reconhecer)
                else:
                    rotina = self.rotinas.obter(argumentos["nome"])
                    if rotina is None:
                        return "Rotina não cadastrada."
                    nome, passos = rotina
                previa = descrever(nome, passos)
                if intencao == "rotinas_ver":
                    return previa
                self._rotina_pendente = passos
                self._rotina_ate = monotonic() + 30
                return previa + "\nDigite confirmar rotina em até 30 segundos ou cancelar."
            if intencao == "rotinas_cadastrar":
                try:
                    return self.rotinas.cadastrar(**argumentos)
                except ValueError as erro:
                    return str(erro)
            if intencao == "conversar":
                if self.modelo is None:
                    return "IA opcional desativada. As ferramentas locais continuam disponíveis."
                try:
                    return self.modelo.responder(argumentos["texto"])
                except (OSError, ValueError, HTTPException, TypeError):
                    return "Modelo indisponível. As ferramentas locais continuam disponíveis."
            if intencao == "info":
                return f"Zero Two {__version__}: assistente local com ferramentas modulares."
            if intencao == "ajuda":
                return (FERRAMENTAS["ajuda"]() +
                        "\nMemória: guarde chave=valor | lembrar chave | memórias | esqueça chave | limpar memória"
                        "\nExemplos naturais: quanto é 2+2? | pode abrir GitHub? | procure sobre Python"
                        "\nTarefas: adicionar tarefa TEXTO | tarefas | concluir tarefa ID | tarefas concluídas | reabrir tarefa ID"
                        "\nTempo: iniciar/pausar/zerar cronômetro | cronômetro | temporizador 5 minutos | cancelar temporizador"
                        "\nComputador: sistema"
                        "\nProjetos: cadastrar projeto NOME=CAMINHO | projetos | analisar projeto NOME | abrir projeto NOME | editar projeto NOME | remover projeto NOME"
                        "\nRotinas: criar rotina NOME=ACAO | ACAO (separe com barra vertical); rotinas; ver rotina NOME; executar rotina NOME; remover rotina NOME; foco 25 minutos"
                        "\nIA opcional: ia sua pergunta")
            if intencao == "abrir":
                alvo = argumentos["alvo"]
                # Só sugere nomes semelhantes; nunca executa uma aproximação.
                if alvo not in ALVOS and alvo.isalpha() and len(alvo) >= 4:
                    sugestoes = get_close_matches(alvo, sorted(ALVOS), n=2, cutoff=0.72)
                    if len(sugestoes) == 1:
                        self._atalho_pendente = sugestoes[0]
                        self._atalho_ate = monotonic() + 30
                        return (f"Você quis dizer {sugestoes[0]}? "
                                "Digite confirmar atalho em até 30 segundos ou cancelar.")
            habilidade = self.registro.obter(intencao)
            if habilidade is None:
                return "Ainda não reconheço esse pedido. Digite ajuda."
            return habilidade.executar(**argumentos)
        except (ValueError, SyntaxError, ArithmeticError, TypeError, OSError,
                RecursionError, sqlite3.Error):
            return "Não consegui executar esse pedido. Confira os valores ou o aplicativo."
