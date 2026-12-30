"""Convierte las fotos (fotos/A, fotos/E...) en puntos de la mano.

Agrega las muestras al CSV de entrenamiento. Solo se guardan coordenadas, nunca
la imagen, así que el CSV se puede publicar sin mostrar a nadie.

python -m comuniquemonos.entrenamiento.extraer fotos
"""

import argparse
import csv
from pathlib import Path

from ..config import PUNTOS_CSV, VOCALES
from ..vision.caracteristicas import puntos_de_mano

COLUMNAS = ["letra", "toma", "mano"] + [f"{eje}{i}" for i in range(21) for eje in "xy"]


def extraer(carpeta, primera_toma=0):
    """Devuelve (filas, fotos en las que no se encontró una mano)."""
    import cv2
    import mediapipe as mp

    filas, sin_mano = [], []
    with mp.solutions.hands.Hands(
        static_image_mode=True, max_num_hands=1, min_detection_confidence=0.3
    ) as manos:
        for vocal in VOCALES:
            fotos = [p for p in (carpeta / vocal).glob("*.jpg") if p.stem.isdigit()]
            for foto in sorted(fotos, key=lambda p: int(p.stem)):
                imagen = cv2.imread(str(foto))
                if imagen is None:
                    sin_mano.append(foto)
                    continue
                r = manos.process(cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB))
                if not r.multi_hand_landmarks:
                    sin_mano.append(foto)
                    continue
                alto, ancho = imagen.shape[:2]
                puntos = puntos_de_mano(r.multi_hand_landmarks[0].landmark, ancho, alto)
                mano = r.multi_handedness[0].classification[0].label
                filas.append(
                    [vocal, primera_toma + int(foto.stem), mano]
                    + [round(float(v), 5) for v in puntos.ravel()]
                )
    return filas, sin_mano


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("fotos", type=Path)
    parser.add_argument("--csv", type=Path, default=PUNTOS_CSV)
    parser.add_argument("--reemplazar", action="store_true", help="descarta las muestras previas")
    args = parser.parse_args()

    previas = []
    if args.csv.exists() and not args.reemplazar:
        with open(args.csv, newline="", encoding="utf-8") as f:
            previas = list(csv.reader(f))[1:]
    primera = max((int(fila[1]) for fila in previas), default=-1) + 1
    nuevas, sin_mano = extraer(args.fotos, primera)
    if not nuevas:
        raise SystemExit(f"No se encontró ninguna mano en {args.fotos}. El CSV no cambió.")
    # Un mismo lote de fotos no debe entrar dos veces: inflaría la evaluación.
    vistas = {tuple(fila[3:]) for fila in previas}
    unicas = [f for f in nuevas if tuple(map(str, f[3:])) not in vistas]
    with open(args.csv, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(COLUMNAS)
        escritor.writerows(previas + unicas)
    print(
        f"{len(unicas)} muestras agregadas, {len(nuevas) - len(unicas)} repetidas, "
        f"{len(sin_mano)} fotos sin mano."
    )


if __name__ == "__main__":
    main()
