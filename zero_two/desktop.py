"""Interface desktop nativa: painel de comando, habilidades e privacidade."""
import queue
import threading
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
from pathlib import Path
from .configuracoes import Preferencias
from . import __version__
from .voz import falar, ouvir

FUNDO = "#101015"
PAINEL = "#191922"
SUPERFICIE = "#22222d"
TEXTO = "#f5edf2"
MUTED = "#b5afbf"
ROSA = "#f2789a"
VERDE = "#8dd9b4"


class Desktop:
    def __init__(self, janela, agente, caminho_voz=None, configuracoes=None):
        self.janela = janela
        self.agente = agente
        self.caminho_voz = caminho_voz
        self.configuracoes = configuracoes
        self.preferencias = configuracoes.carregar() if configuracoes else Preferencias()
        self.eventos = queue.Queue()
        self.ocupado = False
        self.fechado = False
        self.fase = 0
        self.pendencia = None
        self.estado = tk.StringVar(master=janela, value="Pronta")
        self.voz = tk.BooleanVar(master=janela, value=False)
        self.menu_visivel = True
        janela.title(f"Zero Two / {__version__}")
        janela.geometry("1040x700")
        janela.minsize(560, 520)
        janela.configure(bg=FUNDO)
        icone = Path(__file__).parent / "assets" / "zero_two.ico"
        if icone.is_file():
            try:
                janela.iconbitmap(str(icone))
            except tk.TclError:
                pass
        janela.protocol("WM_DELETE_WINDOW", self.fechar)

        topo = tk.Frame(janela, bg=FUNDO, padx=20, pady=14)
        topo.pack(fill="x")
        self.botao(topo, "Menu", self.alternar_menu).pack(side="left", padx=(0, 12))
        self.rotulo(topo, "02 / ZERO TWO", cor=ROSA, tamanho=19, negrito=True).pack(side="left")
        self.rotulo(topo, "VERSÃO  " + __version__, cor=MUTED, tamanho=10).pack(side="right")
        self.botao(topo, "Configurações", self.configurar).pack(side="right", padx=10)
        tk.Frame(janela, height=1, bg=SUPERFICIE).pack(fill="x")

        corpo = tk.Frame(janela, bg=FUNDO)
        corpo.pack(fill="both", expand=True)
        corpo.columnconfigure(1, weight=1)
        corpo.rowconfigure(0, weight=1)
        self.menu = tk.Frame(corpo, bg=PAINEL, padx=14, pady=16)
        self.menu.grid(row=0, column=0, sticky="ns")
        self.rotulo(self.menu, "HABILIDADES", cor=MUTED, fundo=PAINEL,
                    tamanho=10, negrito=True).pack(anchor="w", pady=(0, 10))
        atalhos = [
            ("Matemática", "calc "),
            ("Pesquisa", "pesquise "),
            ("Aplicativos", "abra "),
            ("Data e hora", "hora"),
            ("Guardar nota", "guarde "),
            ("Consultar notas", "memórias"),
            ("Contexto atual", "contexto"),
            ("Rotinas", "rotinas"),
            ("Sugestões", "sugestões"),
        ]
        if agente.modelo is not None:
            atalhos.append(("Modelo local", "ia "))
        self.atalhos = []
        for nome, comando in atalhos:
            botao = self.botao(self.menu, nome, lambda texto=comando: self.rascunho(texto))
            botao.pack(fill="x", pady=2)
            self.atalhos.append(botao)

        projetos = self.botao(self.menu, "Projetos locais", lambda: self.rascunho("projetos"))
        projetos.pack(fill="x", pady=(8, 2))
        cadastrar = self.botao(self.menu, "Cadastrar projeto", self.cadastrar_projeto)
        cadastrar.pack(fill="x", pady=2)
        self.atalhos.extend([projetos, cadastrar])

        self.rotulo(self.menu, "PRIVACIDADE", cor=MUTED, fundo=PAINEL,
                    tamanho=10, negrito=True).pack(anchor="w", pady=(18, 8))
        self.privacidade = self.botao(self.menu, "Dados e memória", self.mostrar_privacidade)
        self.privacidade.pack(fill="x")
        self.rotulo(self.menu, "Sem histórico automático", cor=VERDE, fundo=PAINEL,
                    tamanho=9).pack(anchor="w", pady=(12, 0))
        self.rotulo(self.menu, "IA " + ("configurada" if agente.modelo else "desativada"),
                    cor=MUTED, fundo=PAINEL, tamanho=9).pack(anchor="w")

        principal = tk.Frame(corpo, bg=FUNDO, padx=20, pady=16)
        principal.grid(row=0, column=1, sticky="nsew")
        cabecalho = tk.Frame(principal, bg=FUNDO)
        cabecalho.pack(fill="x", pady=(0, 12))
        self.orbe = tk.Canvas(cabecalho, width=76, height=76, bg=FUNDO,
                              highlightthickness=0)
        self.orbe.pack(side="left", padx=(0, 12))
        self.anel = self.orbe.create_oval(8, 8, 68, 68, outline="#573447", width=2)
        self.arco = self.orbe.create_arc(8, 8, 68, 68, start=30, extent=112,
                                         style="arc", outline=ROSA, width=3)
        self.orbe.create_oval(23, 23, 53, 53, fill=ROSA, outline="")
        self.orbe.create_text(38, 38, text="02", font=("Segoe UI", 10, "bold"), fill=FUNDO)
        descricao = tk.Frame(cabecalho, bg=FUNDO)
        descricao.pack(side="left", fill="x", expand=True)
        self.rotulo(descricao, "Central de comando", tamanho=20, negrito=True).pack(anchor="w")
        tk.Label(descricao, textvariable=self.estado, bg=FUNDO, fg=VERDE,
                 font=("Segoe UI", 11)).pack(anchor="w")
        self.botao(cabecalho, "Limpar tela", self.limpar_tela).pack(side="right")

        utilidades = tk.Frame(principal, bg=FUNDO)
        utilidades.pack(fill="x", pady=(0, 8))
        for nome, comando in [("Tarefas", "tarefas"), ("Cronômetro", "iniciar cronômetro"),
                              ("Timer", "temporizador "), ("Foco", "foco 25 minutos")]:
            botao = self.botao(utilidades, nome, lambda texto=comando: self.rascunho(texto))
            botao.pack(side="left", padx=(0, 4))
            self.atalhos.append(botao)
        self.relogio_util = tk.StringVar(master=janela, value="")
        tk.Label(principal, textvariable=self.relogio_util, bg=FUNDO, fg=MUTED,
                 font=("Segoe UI", 10), anchor="w").pack(fill="x", pady=(0, 8))

        area = tk.Frame(principal, bg=PAINEL)
        area.pack(fill="both", expand=True)
        rolagem = tk.Scrollbar(area)
        rolagem.pack(side="right", fill="y")
        self.conversa = tk.Text(area, bg=PAINEL, fg=TEXTO, relief="flat", padx=16, pady=14,
                               wrap="word", font=("Segoe UI", self.preferencias.tamanho_texto), state="disabled",
                               yscrollcommand=rolagem.set, highlightthickness=0)
        self.conversa.pack(fill="both", expand=True)
        rolagem.config(command=self.conversa.yview)
        self.conversa.tag_configure("zero", foreground=ROSA, font=("Segoe UI", 10, "bold"))
        self.conversa.tag_configure("usuario", foreground=VERDE, font=("Segoe UI", 10, "bold"))
        self.adicionar("ZERO TWO", "Central disponível. Escolha uma habilidade ou digite um comando.")

        tk.Label(principal, text="COMANDO", bg=FUNDO, fg=MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(12, 4))
        linha = tk.Frame(principal, bg=SUPERFICIE, padx=8, pady=5)
        linha.pack(fill="x")
        self.entrada = tk.Entry(linha, bg=SUPERFICIE, fg=TEXTO, insertbackground=TEXTO,
                               relief="flat", font=("Segoe UI", 12))
        self.entrada.pack(side="left", fill="x", expand=True, ipady=7)
        self.enviar = self.botao(linha, "Enviar", self.executar, destaque=True)
        self.enviar.pack(side="right")
        rodape = tk.Frame(principal, bg=FUNDO)
        rodape.pack(fill="x", pady=(8, 0))
        self.controle_voz = tk.Checkbutton(rodape, text="Ler respostas", variable=self.voz,
                                         bg=FUNDO, fg=TEXTO, selectcolor=PAINEL,
                                         activebackground=FUNDO, activeforeground=TEXTO)
        self.controle_voz.pack(side="left")
        self.microfone = None
        if caminho_voz:
            self.microfone = self.botao(rodape, "Microfone", lambda: self.executar(microfone=True))
            self.microfone.pack(side="right")
        self.rotulo(rodape, "Enter para enviar", cor=MUTED, tamanho=9).pack(side="right", padx=8)
        self.entrada.bind("<Return>", lambda evento: self.executar())
        janela.bind("<Control-l>", lambda evento: self.limpar_tela())
        self.entrada.focus_set()
        janela.after(60, self.atualizar)

    def rotulo(self, pai, texto, cor=TEXTO, fundo=FUNDO, tamanho=11, negrito=False):
        return tk.Label(pai, text=texto, fg=cor, bg=fundo,
                        font=("Segoe UI", tamanho, "bold" if negrito else "normal"))

    def botao(self, pai, texto, acao, destaque=False):
        return tk.Button(pai, text=texto, command=acao, relief="flat", bd=0,
                         bg=ROSA if destaque else SUPERFICIE,
                         fg=FUNDO if destaque else TEXTO,
                         activebackground="#f8a1b8" if destaque else "#373745",
                         activeforeground=FUNDO if destaque else TEXTO,
                         disabledforeground=MUTED, padx=12, pady=7,
                         font=("Segoe UI", 10), cursor="hand2", anchor="w")

    def alternar_menu(self):
        self.menu_visivel = not self.menu_visivel
        if self.menu_visivel:
            self.menu.grid()
        else:
            self.menu.grid_remove()

    def adicionar(self, autor, texto):
        self.conversa.config(state="normal")
        self.conversa.insert("end", autor + "\n", "zero" if autor == "ZERO TWO" else "usuario")
        self.conversa.insert("end", texto + "\n\n")
        self.conversa.config(state="disabled")
        self.conversa.see("end")

    def limpar_tela(self):
        if self.ocupado:
            return
        self.conversa.config(state="normal")
        self.conversa.delete("1.0", "end")
        self.agente.cancelar_pendencias()
        self.conversa.config(state="disabled")
        self.adicionar("ZERO TWO", "Tela limpa. Confirmações pendentes canceladas. Dados salvos preservados.")

    def mostrar_privacidade(self):
        if self.ocupado:
            return
        self.adicionar("ZERO TWO", "A conversa fica nesta janela e não é salva automaticamente.\n"
                       "O contexto de projeto é temporário e pode ser limpo com limpar contexto.\n"
                       "Notas, tarefas, rotinas e caminhos de projetos são locais, sem criptografia própria. Não guarde senhas.\n"
                       "Use memórias para consultar chaves ou limpar memória para solicitar exclusão.\n"
                       "A IA recebe somente o texto enviado com o prefixo ia. "
                       "A leitura em voz alta é opcional.")
        self.rascunho("memórias")

    def configurar(self):
        if self.ocupado:
            return
        dialogo = tk.Toplevel(self.janela)
        dialogo.title("Preferências")
        dialogo.configure(bg=FUNDO, padx=20, pady=20)
        dialogo.transient(self.janela)
        dialogo.grab_set()
        som = tk.BooleanVar(master=dialogo, value=self.preferencias.som_temporizador)
        animacao = tk.BooleanVar(master=dialogo, value=self.preferencias.animacao)
        fonte = tk.StringVar(master=dialogo, value=str(self.preferencias.tamanho_texto))
        self.rotulo(dialogo, "Configurações locais", cor=ROSA, tamanho=16, negrito=True).pack(anchor="w")
        for texto, variavel in [("Som do temporizador", som), ("Animação de atividade", animacao)]:
            tk.Checkbutton(dialogo, text=texto, variable=variavel, bg=FUNDO,
                           fg=TEXTO, selectcolor=PAINEL, activebackground=FUNDO,
                           activeforeground=TEXTO).pack(anchor="w", pady=5)
        self.rotulo(dialogo, "Tamanho do texto").pack(anchor="w")
        tk.Spinbox(dialogo, from_=10, to=16, textvariable=fonte, width=5).pack(anchor="w")

        def salvar():
            try:
                preferencias = Preferencias(som.get(), animacao.get(), int(fonte.get()))
                if self.configuracoes:
                    self.configuracoes.salvar(preferencias)
                self.preferencias = preferencias
                self.conversa.configure(font=("Segoe UI", preferencias.tamanho_texto))
                dialogo.destroy()
            except (ValueError, OSError):
                messagebox.showerror("Preferências", "Valores inválidos ou falha ao salvar.", parent=dialogo)

        self.botao(dialogo, "Salvar", salvar, destaque=True).pack(fill="x", pady=(15, 4))
        self.botao(dialogo, "Cancelar", dialogo.destroy).pack(fill="x")

    def cadastrar_projeto(self):
        if self.ocupado:
            return
        pasta = filedialog.askdirectory(parent=self.janela, mustexist=True, title="Pasta do projeto")
        if not pasta:
            return
        nome = simpledialog.askstring("Projeto", "Nome do projeto:", parent=self.janela)
        if nome and "=" not in nome:
            self.rascunho(f"cadastrar projeto {nome}={pasta}")

    def rascunho(self, texto):
        if self.ocupado:
            return
        self.entrada.delete(0, "end")
        self.entrada.insert(0, texto)
        self.entrada.focus_set()

    def definir_ocupado(self, valor):
        self.ocupado = valor
        estado = "disabled" if valor else "normal"
        for controle in [self.enviar, self.entrada, self.controle_voz, self.privacidade, *self.atalhos]:
            controle.config(state=estado)
        if self.microfone:
            self.microfone.config(state=estado)

    def executar(self, microfone=False):
        if self.ocupado or self.fechado:
            return
        texto = self.entrada.get().strip()
        if not microfone and not texto:
            return
        if not microfone:
            self.entrada.delete(0, "end")
            self.adicionar("VOCÊ", texto)
        self.definir_ocupado(True)
        ler = self.voz.get()
        self.estado.set("Ouvindo..." if microfone else "Processando...")

        def trabalho():
            try:
                if microfone:
                    self.eventos.put(("transcricao", ouvir(self.caminho_voz)))
                else:
                    resposta = self.agente.responder(texto)
                    self.eventos.put(("resposta", resposta))
                    if ler:
                        falar(resposta)
            except Exception:
                self.eventos.put(("erro", "Operação indisponível. Confira dependências ou dispositivo."))
            finally:
                self.eventos.put(("fim", ""))

        threading.Thread(target=trabalho, daemon=True).start()

    def atualizar(self):
        if self.fechado:
            return
        while True:
            try:
                tipo, valor = self.eventos.get_nowait()
            except queue.Empty:
                break
            if tipo == "fim":
                self.definir_ocupado(False)
                self.estado.set("Pronta")
                if self.pendencia is not None:
                    self.rascunho(self.pendencia)
                    self.pendencia = None
            elif tipo == "transcricao":
                self.pendencia = valor
                self.adicionar("ZERO TWO", "Revise a transcrição e envie." if valor else "Não captei fala.")
            else:
                self.adicionar("ZERO TWO", valor)
        aviso = self.agente.tempo.aviso()
        if aviso:
            self.adicionar("ZERO TWO", aviso)
            if self.preferencias.som_temporizador:
                self.janela.bell()
        self.relogio_util.set(self.agente.tempo.cronometro_status() + "  |  " +
                              self.agente.tempo.temporizador_status())
        # Anima apenas um arco durante processamento; nenhum loop gráfico pesado.
        if self.ocupado and self.preferencias.animacao:
            self.fase = (self.fase + 13) % 360
            self.orbe.itemconfigure(self.arco, start=self.fase)
        self.janela.after(60 if self.ocupado else 150, self.atualizar)

    def fechar(self):
        # Evita interromper gravações ou operações em andamento.
        if self.ocupado:
            self.estado.set("Aguarde a operação terminar para fechar.")
            return
        self.fechado = True
        self.agente.cancelar_pendencias()
        self.janela.destroy()


def abrir_desktop(agente, caminho_voz=None, configuracoes=None):
    janela = tk.Tk()
    Desktop(janela, agente, caminho_voz, configuracoes)
    janela.mainloop()
