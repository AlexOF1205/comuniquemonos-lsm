import numpy as np
import pytest

from comuniquemonos.config import VOCALES, fuente_de_camara
from comuniquemonos.entrenamiento.evaluar import evaluar
from comuniquemonos.vision import clasificador
from comuniquemonos.vision.camara import Sostenido
from comuniquemonos.vision.caracteristicas import normalizar


@pytest.fixture(scope="module")
def muestras():
    return clasificador.leer_puntos()


def test_datos_equilibrados(muestras):
    puntos, letras, _ = muestras
    assert puntos.shape == (len(letras), 21, 2)
    assert set(letras) == set(VOCALES)


def test_normalizar_ignora_posicion_y_distancia(muestras):
    mano = muestras[0][0]
    np.testing.assert_allclose(normalizar(mano), normalizar(mano * 0.4 + [0.3, -0.2]), atol=1e-9)


def test_normalizar_soporta_puntos_iguales():
    assert np.isfinite(normalizar(np.ones((21, 2)))).all()


def test_reconoce_tomas_no_vistas():
    for nombre, (acierto, aceptadas) in evaluar().items():
        assert acierto >= 0.95, nombre
        assert aceptadas >= 0.9, nombre


def test_modelo_se_guarda_y_se_recupera_si_se_dana(muestras):
    puntos, letras, _ = muestras
    clasificador.Clasificador.cargar()
    ruta = clasificador._ruta_modelo()
    assert ruta.exists()
    ruta.write_bytes(b"")
    letra, confianza = clasificador.Clasificador.cargar().predecir(puntos[0])
    assert letra == letras[0]
    assert 0.8 <= confianza <= 1


def test_sostenido_exige_lecturas_seguidas():
    s = Sostenido(3)
    assert [s.agregar(x) for x in (True, True, False, True, True, True)] == [False] * 5 + [True]


def test_fuente_de_camara():
    assert fuente_de_camara("1") == 1
    assert fuente_de_camara("http://10.0.0.2:4747/video") == "http://10.0.0.2:4747/video"
