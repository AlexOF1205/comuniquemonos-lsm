"""Modelo que distingue las vocales a partir de los puntos de la mano."""

import csv
import hashlib
import os
import pickle

import numpy as np
import sklearn
from sklearn.ensemble import RandomForestClassifier

from ..config import DATOS_USUARIO, PUNTOS_CSV
from .caracteristicas import aumentar, normalizar

# Cambia este número si modificas las características o el modelo.
VERSION_MODELO = 1


def leer_puntos(ruta=PUNTOS_CSV):
    """Devuelve (puntos, letras, tomas) del CSV de entrenamiento."""
    with open(ruta, newline="", encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    if not filas:
        raise ValueError(f"{ruta} no contiene muestras")
    puntos = np.array(
        [[[float(fila[f"x{i}"]), float(fila[f"y{i}"])] for i in range(21)] for fila in filas]
    )
    letras = np.array([fila["letra"] for fila in filas])
    tomas = np.array([int(fila["toma"]) for fila in filas])
    return puntos, letras, tomas


def entrenar(puntos, letras):
    x, y = aumentar(puntos, letras)
    return RandomForestClassifier(n_estimators=100, random_state=0).fit(normalizar(x), y)


def _ruta_modelo():
    # El nombre cambia con los datos y la versión de scikit-learn, de modo que
    # nunca se carga un modelo viejo o incompatible.
    clave = f"{VERSION_MODELO}|{sklearn.__version__}|{np.__version__}|".encode()
    huella = hashlib.sha256(clave + PUNTOS_CSV.read_bytes()).hexdigest()[:12]
    return DATOS_USUARIO / f"modelo-{huella}.pickle"


class Clasificador:
    def __init__(self, modelo):
        self.modelo = modelo
        # Con una sola muestra, repartir el trabajo entre hilos solo estorba.
        self.modelo.n_jobs = None

    @classmethod
    def cargar(cls):
        """Usa el modelo guardado o lo entrena la primera vez (unos segundos)."""
        ruta = _ruta_modelo()
        try:
            with open(ruta, "rb") as f:
                return cls(pickle.load(f))
        except (OSError, EOFError, pickle.UnpicklingError):
            pass
        modelo = entrenar(*leer_puntos()[:2])
        ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = ruta.with_suffix(".tmp")
        with open(temporal, "wb") as f:
            pickle.dump(modelo, f)
        os.replace(temporal, ruta)
        return cls(modelo)

    def predecir(self, puntos):
        """Devuelve (letra, confianza) para una mano."""
        probabilidades = self.modelo.predict_proba(normalizar(puntos))[0]
        i = int(probabilidades.argmax())
        return str(self.modelo.classes_[i]), float(probabilidades[i])
