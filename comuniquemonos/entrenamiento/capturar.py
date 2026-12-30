"""Toma fotos de cada vocal para ampliar los datos de entrenamiento.

python -m comuniquemonos.entrenamiento.capturar --camara 0 --salida fotos
"""

import argparse
from pathlib import Path

from ..config import VOCALES, fuente_de_camara
from ..vision.camara import abrir_captura

ESC = 27


def main():
    import cv2

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--camara", default="0", help="número de cámara o URL")
    parser.add_argument("--salida", type=Path, default=Path("fotos"))
    parser.add_argument("--cantidad", type=int, default=100, help="fotos por vocal")
    args = parser.parse_args()

    captura = abrir_captura(fuente_de_camara(args.camara))
    if not captura.isOpened():
        raise SystemExit("No se pudo abrir la cámara.")
    try:
        for vocal in VOCALES:
            carpeta = args.salida / vocal
            carpeta.mkdir(parents=True, exist_ok=True)
            # Continúa la numeración para no borrar fotos anteriores.
            numeros = [int(p.stem) for p in carpeta.glob("*.jpg") if p.stem.isdigit()]
            siguiente = max(numeros, default=-1) + 1
            tomadas, grabando, fallos = 0, False, 0
            while tomadas < args.cantidad:
                ok, cuadro = captura.read()
                if not ok:
                    fallos += 1
                    if fallos >= 100:
                        raise SystemExit("Se perdió la señal de la cámara.")
                    cv2.waitKey(25)
                    continue
                fallos = 0
                vista = cuadro.copy()
                texto = f"{vocal}: {tomadas}/{args.cantidad}" if grabando else f"{vocal}: pulsa Q"
                cv2.putText(vista, texto, (40, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 200, 0), 3)
                cv2.imshow("Captura (ESC para salir)", vista)
                tecla = cv2.waitKey(25) & 0xFF
                if tecla == ESC:
                    return
                if tecla in (ord("q"), ord("Q")):
                    grabando = True
                elif grabando:
                    cv2.imwrite(str(carpeta / f"{siguiente + tomadas}.jpg"), cuadro)
                    tomadas += 1
    finally:
        captura.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
