import argparse
from threading import Event, Thread
from . import __version__
from .agente import ZeroTwo
from .intencoes import normalizar
from .memoria import Memoria
from .modelos import OllamaLocal


def main(argv=None):
    parser = argparse.ArgumentParser(description="Zero Two")
    parser.add_argument("--desktop", action="store_true")
    parser.add_argument("--modelo", help="Modelo Ollama já instalado, opcional")
    parser.add_argument("--memoria", help="Caminho alternativo do banco SQLite")
    parser.add_argument("--voz-modelo", help="Pasta de modelo Vosk local para o desktop")
    parser.add_argument("--config", help="Caminho alternativo das preferências")
    parser.add_argument("--autoteste", action="store_true", help=argparse.SUPPRESS)
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args(argv)
    if args.autoteste:
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as pasta:
            teste = ZeroTwo(memoria=Memoria(Path(pasta) / "teste.db"))
            if teste.responder("calc 2+2") != "4":
                return 1
            teste.responder("guarde teste=ok")
            if teste.responder("lembrar teste") != "ok":
                return 1
            if __version__ not in teste.responder("info"):
                return 1
            if "adicionada" not in teste.responder("adicionar tarefa Validar"):
                return 1
            teste.responder("criar rotina foco=tarefas | temporizador 1 minuto")
            if "confirmar rotina" not in teste.responder("executar rotina foco"):
                return 1
            if "Temporizador iniciado" not in teste.responder("confirmar rotina"):
                return 1
            if "Validar" not in ZeroTwo(memoria=teste.memoria).responder("tarefas"):
                return 1
        return 0
    agente = ZeroTwo(memoria=Memoria(args.memoria),
                     modelo=OllamaLocal(args.modelo) if args.modelo else None)
    if args.desktop:
        try:
            from .desktop import abrir_desktop
            from .configuracoes import Configuracoes
            abrir_desktop(agente, args.voz_modelo, Configuracoes(args.config))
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
    raise SystemExit(main())
