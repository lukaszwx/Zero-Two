"""Interface desktop Tkinter. Trabalho lento não bloqueia o loop visual."""
import queue
import threading
import tkinter as tk
from . import __version__
from .voz import falar, ouvir

FUNDO = "#101016"
PAINEL = "#191923"
TEXTO = "#f5edf2"
ROSA = "#f2789a"


def abrir_desktop(agente, caminho_voz=None):
    janela = tk.Tk()
    janela.title(f"Zero Two {__version__}")
    janela.geometry("760x600")
    janela.minsize(400, 440)
    janela.configure(bg=FUNDO)
    margem = tk.Frame(janela, bg=FUNDO, padx=24, pady=20)
    margem.pack(fill="both", expand=True)
    tk.Label(margem, text="02  /  ZERO TWO", bg=FUNDO, fg=ROSA,
             font=("Segoe UI", 21, "bold")).pack(anchor="w")
    estado = tk.StringVar(value="Núcleo local disponível")
    tk.Label(margem, textvariable=estado, bg=FUNDO, fg="#b9b4c0").pack(anchor="w", pady=(0, 16))
    conversa = tk.Text(margem, bg=PAINEL, fg=TEXTO, relief="flat", padx=14, pady=14,
                       wrap="word", font=("Segoe UI", 11), state="disabled")
    conversa.pack(fill="both", expand=True)

    def adicionar(autor, texto):
        conversa.config(state="normal")
        conversa.insert("end", f"{autor}\n{texto}\n\n")
        conversa.config(state="disabled")
        conversa.see("end")

    adicionar("ZERO TWO", "Olá. Digite ajuda para explorar minhas habilidades.")
    entrada = tk.Entry(margem, bg=PAINEL, fg=TEXTO, insertbackground=TEXTO,
                       relief="flat", font=("Segoe UI", 12))
    entrada.pack(fill="x", ipady=10, pady=(12, 8))
    barra = tk.Frame(margem, bg=FUNDO)
    barra.pack(fill="x")
    voz = tk.BooleanVar(value=False)
    tk.Checkbutton(barra, text="Ler respostas em voz alta", variable=voz, bg=FUNDO,
                   fg=TEXTO, selectcolor=PAINEL, activebackground=FUNDO,
                   activeforeground=TEXTO).pack(side="left")
    eventos = queue.Queue()
    ocupado = False

    def executar(texto=None, microfone=False):
        nonlocal ocupado
        if ocupado:
            return
        if not microfone:
            texto = entrada.get().strip() if texto is None else texto
            if not texto:
                return
            entrada.delete(0, "end")
            adicionar("VOCÊ", texto)
        ocupado = True
        ler = voz.get()
        estado.set("Ouvindo por 5 segundos..." if microfone else "Processando...")

        def trabalho():
            try:
                if microfone:
                    transcricao = ouvir(caminho_voz)
                    eventos.put(("transcricao", transcricao))
                    return
                resposta = agente.responder(texto)
                eventos.put(("resposta", resposta))
                if ler:
                    falar(resposta)
            except Exception:
                eventos.put(("erro", "Operação indisponível. Confira as dependências ou o dispositivo."))
            finally:
                eventos.put(("fim", ""))

        threading.Thread(target=trabalho, daemon=True).start()

    def atualizar():
        nonlocal ocupado
        while True:
            try:
                tipo, valor = eventos.get_nowait()
            except queue.Empty:
                break
            if tipo == "fim":
                ocupado = False
                estado.set("Núcleo local disponível")
            elif tipo == "transcricao":
                # Transcrição é apenas rascunho; o usuário revisa e envia.
                entrada.delete(0, "end")
                entrada.insert(0, valor)
                entrada.focus_set()
            else:
                adicionar("ZERO TWO", valor)
        janela.after(80, atualizar)

    tk.Button(barra, text="Enviar", command=executar, bg=ROSA, fg=FUNDO,
              relief="flat", padx=18, pady=6).pack(side="right")
    if caminho_voz:
        tk.Button(barra, text="Microfone", command=lambda: executar(microfone=True),
                  bg=PAINEL, fg=TEXTO, relief="flat", padx=12, pady=6).pack(side="right", padx=6)
    entrada.bind("<Return>", lambda evento: executar())
    entrada.focus_set()
    janela.after(80, atualizar)
    janela.mainloop()
