"""Lee la cámara y reconoce señas en un hilo aparte."""

import sys
import threading
import time
from dataclasses import dataclass

import numpy as np

from ..config import UMBRAL_CONFIANZA

# Solo un hilo usa la cámara a la vez: si se cambia rápido de pantalla, el
# nuevo espera a que el anterior la libere.
_turno = threading.Lock()


@dataclass
class Lectura:
    numero: int
    imagen: np.ndarray  # RGB, en espejo, lista para mostrar
    hay_mano: bool = False
    letra: str = ""  # vacía si la confianza no alcanza
    confianza: float = 0.0


class Sostenido:
    """Cuenta lecturas seguidas de la letra buscada."""

    def __init__(self, necesarias):
        self.necesarias = necesarias
        self.cuenta = 0

    def agregar(self, coincide):
        self.cuenta = self.cuenta + 1 if coincide else 0
        return self.cuenta >= self.necesarias

    @property
    def avance(self):
        return min(self.cuenta / self.necesarias, 1.0)


def abrir_captura(fuente):
    import cv2

    if sys.platform == "win32" and isinstance(fuente, int):
        # DirectShow abre la cámara mucho más rápido que el modo por defecto.
        captura = cv2.VideoCapture(fuente, cv2.CAP_DSHOW)
        if captura.isOpened():
            return captura
        captura.release()
    return cv2.VideoCapture(fuente)


class Camara:
    """La interfaz consulta `lectura` y `error`; el hilo nunca toca Tk."""

    def __init__(self, fuente):
        self.fuente = fuente
        self.lectura = None
        self.error = ""
        self._parar = threading.Event()
        self._hilo = threading.Thread(target=self._trabajar, daemon=True)

    def iniciar(self):
        self._hilo.start()

    def detener(self, esperar=0):
        self._parar.set()
        if esperar and self._hilo.is_alive():
            self._hilo.join(esperar)

    def _trabajar(self):
        with _turno:
            if self._parar.is_set():
                return
            try:
                self._leer()
            except Exception as e:  # el hilo no debe morir sin avisar en pantalla
                self.error = f"Error al procesar el video: {e}"

    def _leer(self):
        # Se importan aquí porque tardan segundos y congelarían la ventana.
        import cv2
        import mediapipe as mp

        from .caracteristicas import puntos_de_mano
        from .clasificador import Clasificador

        clasificador = Clasificador.cargar()
        soluciones = mp.solutions
        captura = abrir_captura(self.fuente)
        try:
            if not captura.isOpened():
                self.error = (
                    "No se pudo abrir la cámara. Revisa que esté conectada y que "
                    "ningún otro programa la esté usando."
                )
                return
            with soluciones.hands.Hands(
                max_num_hands=1, min_detection_confidence=0.5, min_tracking_confidence=0.5
            ) as manos:
                numero = fallos = 0
                while not self._parar.is_set():
                    ok, cuadro = captura.read()
                    if not ok:
                        fallos += 1
                        if fallos >= 30:
                            self.error = "Se perdió la señal de la cámara."
                            return
                        time.sleep(0.05)
                        continue
                    fallos = 0
                    numero += 1
                    rgb = cv2.cvtColor(cuadro, cv2.COLOR_BGR2RGB)
                    alto, ancho = rgb.shape[:2]
                    encontradas = manos.process(rgb).multi_hand_landmarks
                    letra, confianza = "", 0.0
                    if encontradas:
                        puntos = puntos_de_mano(encontradas[0].landmark, ancho, alto)
                        letra, confianza = clasificador.predecir(puntos)
                        if confianza < UMBRAL_CONFIANZA:
                            letra = ""
                        soluciones.drawing_utils.draw_landmarks(
                            rgb, encontradas[0], soluciones.hands.HAND_CONNECTIONS
                        )
                    self.lectura = Lectura(
                        numero, cv2.flip(rgb, 1), bool(encontradas), letra, confianza
                    )
        finally:
            captura.release()
