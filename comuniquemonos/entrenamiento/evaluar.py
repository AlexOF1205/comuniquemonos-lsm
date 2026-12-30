"""Mide el modelo con tomas que no vio al entrenar.

Las fotos de una ráfaga son casi idénticas. Si se reparten al azar entre
entrenamiento y prueba, el resultado sale inflado; por eso aquí se separan
bloques seguidos de 20 tomas.

python -m comuniquemonos.entrenamiento.evaluar
"""

import numpy as np

from ..config import UMBRAL_CONFIANZA
from ..vision.caracteristicas import normalizar
from ..vision.clasificador import entrenar, leer_puntos


def _girar(puntos, grados):
    a = np.radians(grados)
    return puntos @ np.array([[np.cos(a), np.sin(a)], [-np.sin(a), np.cos(a)]])


VARIANTES = {
    "Sin cambios": lambda p: p,
    "Mano a la mitad de tamaño": lambda p: p * 0.5,
    "Mano contraria (espejo)": lambda p: p * [-1, 1],
    "Mano girada 15 grados": lambda p: _girar(p, 15),
}


def evaluar(bloques=5):
    """Devuelve {variante: (acierto, acierto con confianza suficiente)}."""
    puntos, letras, tomas = leer_puntos()
    grupo = (tomas // 20) % bloques
    resultados = {nombre: [] for nombre in VARIANTES}
    for b in range(bloques):
        prueba = grupo == b
        modelo = entrenar(puntos[~prueba], letras[~prueba])
        for nombre, cambiar in VARIANTES.items():
            p = modelo.predict_proba(normalizar(cambiar(puntos[prueba])))
            bien = modelo.classes_[p.argmax(axis=1)] == letras[prueba]
            resultados[nombre].append((bien.mean(), (bien & (p.max(axis=1) >= UMBRAL_CONFIANZA)).mean()))
    return {nombre: tuple(np.mean(v, axis=0)) for nombre, v in resultados.items()}


def main():
    print(f"{'Prueba':<28}{'Acierto':>9}{'Aceptadas':>11}")
    for nombre, (acierto, aceptadas) in evaluar().items():
        print(f"{nombre:<28}{acierto:>9.1%}{aceptadas:>11.1%}")


if __name__ == "__main__":
    main()
