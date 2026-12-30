"""Convierte los 21 puntos de la mano en números comparables entre sí."""

import numpy as np


def puntos_de_mano(landmarks, ancho, alto):
    """Pasa los puntos de MediaPipe a una matriz (21, 2) sin deformar.

    MediaPipe divide x entre el ancho e y entre el alto, así que la misma mano
    cambia de forma entre una cámara 4:3 y una 16:9. Aquí se corrige.
    """
    proporcion = ancho / alto
    return np.array([[p.x * proporcion, p.y] for p in landmarks], dtype=float)


def normalizar(puntos):
    """Centra en la muñeca y escala por el tamaño de la mano.

    Acepta una mano (21, 2) o varias (n, 21, 2) y devuelve (n, 42). El
    resultado no depende de la posición ni de la distancia a la cámara.
    """
    puntos = np.asarray(puntos, dtype=float).reshape(-1, 21, 2)
    centrados = puntos - puntos[:, :1]
    tamano = np.linalg.norm(centrados, axis=2).max(axis=1)
    tamano[tamano == 0] = 1.0
    return (centrados / tamano[:, None, None]).reshape(len(puntos), -1)


def aumentar(puntos, etiquetas, giros=(-20, -10, 0, 10, 20)):
    """Agrega copias giradas y en espejo, para reconocer ambas manos."""
    copias = []
    for espejo in (1, -1):
        for grados in giros:
            a = np.radians(grados)
            giro = np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])
            copias.append((puntos * [espejo, 1]) @ giro)
    return np.concatenate(copias), np.tile(etiquetas, len(copias))
