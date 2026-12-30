"""Rutas y ajustes compartidos por toda la aplicación."""

import os
from pathlib import Path

PAQUETE = Path(__file__).resolve().parent
RECURSOS = PAQUETE / "recursos"
PUNTOS_CSV = PAQUETE / "datos" / "puntos_vocales.csv"

# Aquí se guardan el progreso y el modelo entrenado, fuera del repositorio.
DATOS_USUARIO = Path(os.environ.get("COMUNIQUEMONOS_DATOS", Path.home() / ".comuniquemonos"))

VOCALES = ("A", "E", "I", "O", "U")

# Confianza mínima para aceptar una letra.
UMBRAL_CONFIANZA = 0.8
# Fotogramas seguidos con la misma letra para dar la seña por correcta.
FOTOGRAMAS_SOSTENIDOS = 10


def fuente_de_camara(texto):
    """Convierte "0" en el número de cámara 0 y deja intactas las URL y rutas."""
    texto = str(texto).strip()
    return int(texto) if texto.isdigit() else texto
