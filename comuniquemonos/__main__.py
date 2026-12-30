"""Punto de entrada: python -m comuniquemonos"""

import argparse
import os

from . import __version__
from .config import fuente_de_camara


def main():
    parser = argparse.ArgumentParser(prog="comuniquemonos", description=__doc__)
    parser.add_argument(
        "--camara",
        default=os.environ.get("COMUNIQUEMONOS_CAMARA", "0"),
        help="número de cámara (0, 1...) o URL de video, por ejemplo la de DroidCam",
    )
    parser.add_argument("--version", action="version", version=__version__)
    args = parser.parse_args()

    from .interfaz.app import App

    App(fuente_de_camara(args.camara)).mainloop()


if __name__ == "__main__":
    main()
