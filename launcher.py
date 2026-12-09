"""Entrada do aplicativo desktop empacotado."""
import sys
from zero_two.__main__ import main

if __name__ == "__main__":
    try:
        raise SystemExit(main(["--desktop", *sys.argv[1:]]))
    except Exception as erro:
        if "--autoteste" not in sys.argv:
            try:
                from tkinter import messagebox
                messagebox.showerror("Zero Two", f"Não foi possível iniciar o aplicativo ({type(erro).__name__}).")
            except Exception:
                pass
        raise SystemExit(1)
