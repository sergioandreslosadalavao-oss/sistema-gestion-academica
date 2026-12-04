"""Punto de entrada de la aplicación de consola (ahora con persistencia)."""

from src.fabrica import construir_sistema
from src.ui.menu import Menu


def main():
    Menu(construir_sistema()).iniciar()


if __name__ == "__main__":
    main()
