"""Ferramentas explícitas. Sem shell e sem execução de comandos arbitrários."""
from datetime import datetime
import subprocess
import sys
from urllib.parse import urlencode
import webbrowser

from .matematica import calcular

SITES = {
    "google": "https://www.google.com/",
    "github": "https://github.com/",
    "youtube": "https://www.youtube.com/",
    "spotify": "https://open.spotify.com/",
}
APLICATIVOS_WINDOWS = {"calculadora": "calc.exe", "bloco de notas": "notepad.exe"}


def abrir_navegador(url):
    if not webbrowser.open(url):
        return "Não consegui abrir o navegador."
    return "Solicitação enviada ao navegador."


def pesquisar(consulta):
    if not consulta.strip() or len(consulta) > 500:
        raise ValueError("Informe uma consulta de até 500 caracteres.")
    return abrir_navegador("https://www.google.com/search?" + urlencode({"q": consulta}))


def abrir(alvo):
    if alvo in SITES:
        return abrir_navegador(SITES[alvo])
    if alvo in APLICATIVOS_WINDOWS:
        if sys.platform != "win32":
            return "Este atalho está disponível apenas no Windows."
        subprocess.Popen([APLICATIVOS_WINDOWS[alvo]], shell=False)
        return f"Aplicativo solicitado: {alvo}."
    return "Atalho desconhecido. Digite ajuda."


def ajuda():
    return ("Comandos: oi | info | ping | hora | data | calc 2+2 | "
            "pesquise Python | abra Google/GitHub/YouTube/Spotify | "
            "abra calculadora/bloco de notas (Windows) | sair")


FERRAMENTAS = {
    "saudar": lambda: "Oi! Sou a Zero Two. Em que posso ajudar?",
    "info": lambda: "Zero Two 0.1.0: assistente local com ferramentas modulares.",
    "ajuda": ajuda,
    "ping": lambda: "Pong! Núcleo local disponível.",
    "hora": lambda: datetime.now().strftime("%H:%M:%S"),
    "data": lambda: datetime.now().strftime("%d/%m/%Y"),
    "calcular": lambda expressao: str(calcular(expressao)),
    "pesquisar": pesquisar,
    "abrir": abrir,
}
