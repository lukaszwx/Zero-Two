from .agente import ZeroTwo
from .intencoes import normalizar


def main():
    assistente = ZeroTwo()
    print("ZERO TWO | Núcleo local 0.1.0")
    print("Digite ajuda para ver os comandos.")
    while True:
        try:
            texto = input("\nVocê: ")
        except (EOFError, KeyboardInterrupt):
            print("\nAté logo.")
            break
        if normalizar(texto) == "sair":
            print("Até logo.")
            break
        print("Zero Two:", assistente.responder(texto))


if __name__ == "__main__":
    main()
