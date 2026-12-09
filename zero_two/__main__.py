import argparse
from threading import Event, Thread
from . import __version__
from .agente import ZeroTwo
from .intencoes import normalizar
from .memoria import Memoria
from .modelos import OllamaLocal


def main():
    parser = argparse.ArgumentParser(description="Zero Two")
    parser.add_argument("--desktop", action="store_true")
    parser.add_argument("--modelo", help="Modelo Ollama já instalado, opcional")
    parser.add_argument("--memoria", help="Caminho alternativo do banco SQLite")
    parser.add_argument("--voz-modelo", help="Pasta de modelo Vosk local para o desktop")
    args = parser.parse_args()
    agente = ZeroTwo(memoria=Memoria(args.memoria),
                     modelo=OllamaLocal(args.modelo) if args.modelo else None)
    if args.desktop:
        try:
            from .desktop import abrir_desktop
            abrir_desktop(agente, args.voz_modelo)
        except (ImportError, RuntimeError) as erro:
            parser.exit(1, f"Interface indisponível: {erro}\n")
        return
    print(f"ZERO TWO | Núcleo local {__version__}")
    print("Digite ajuda para ver os comandos.")
    encerrar = Event()

    def verificar_tempo():
        while not encerrar.wait(0.2):
            aviso = agente.tempo.aviso()
            if aviso:
                print("\nZero Two:", aviso, flush=True)

    observador = Thread(target=verificar_tempo, daemon=True)
    observador.start()
    try:
        while True:
            try:
                texto = input("\nVocê: ")
            except (EOFError, KeyboardInterrupt):
                print("\nAté logo.")
                break
            if normalizar(texto) == "sair":
                print("Até logo.")
                break
            print("Zero Two:", agente.responder(texto))
    finally:
        encerrar.set()
        observador.join(timeout=1)


if __name__ == "__main__":
    main()
