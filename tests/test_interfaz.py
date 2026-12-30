import tkinter as tk

import numpy as np
import pytest

from comuniquemonos.config import FOTOGRAMAS_SOSTENIDOS, VOCALES
from comuniquemonos.interfaz import pantallas
from comuniquemonos.vision.camara import Lectura


class CamaraFalsa:
    def __init__(self, fuente):
        self.lectura, self.error = None, ""

    def iniciar(self):
        pass

    def detener(self, esperar=0):
        pass


@pytest.fixture
def app(monkeypatch):
    from comuniquemonos.interfaz.app import App

    monkeypatch.setattr(pantallas, "Camara", CamaraFalsa)
    try:
        ventana = App()
    except tk.TclError:
        pytest.skip("No hay pantalla disponible")
    ventana.pantalla.nombre.set("Prueba")
    ventana.pantalla.entrar()
    yield ventana
    ventana.cerrar()


def leer(pantalla, letra):
    imagen = np.zeros((48, 64, 3), dtype=np.uint8)
    pantalla.al_leer(Lectura(1, imagen, True, letra, 0.95))


def test_leccion_completa_vuelve_al_inicio(app):
    app.mostrar(pantallas.PracticaGuiada)
    practica = app.pantalla
    for vocal in VOCALES:
        assert practica.vocal == vocal
        leer(practica, "E" if vocal != "E" else "A")
        assert not practica.lograda
        for _ in range(FOTOGRAMAS_SOSTENIDOS):
            leer(practica, vocal)
        assert practica.lograda
        practica.siguiente()
    assert isinstance(app.pantalla, pantallas.Inicio)
    assert app.progreso.leccion_completa


def test_todas_las_pantallas_abren_varias_veces(app):
    from comuniquemonos.interfaz.app import OPCIONES

    for _ in range(2):
        for clase in (*OPCIONES.values(), pantallas.Leccion, pantallas.PracticaGuiada):
            app.mostrar(clase)
            app.update()
            assert isinstance(app.pantalla, clase)


def test_error_de_camara_permite_reintentar(app):
    app.mostrar(pantallas.PracticaGuiada)
    practica = app.pantalla
    practica.camara.error = "Sin cámara"
    practica._revisar()
    assert practica.camara is None
    assert practica.boton.cget("text") == "Reintentar"
    practica.siguiente()
    assert practica.camara is not None
