"""Colores, imágenes y botones que comparten las pantallas."""

import tkinter as tk

from PIL import Image, ImageTk

from ..config import RECURSOS

FONDO = "#F3F1EA"
TARJETA = "#FFFFFF"
MENU = "#2B2B2B"
MENU_ACTIVO = "#454545"
TEXTO = "#222222"
SUAVE = "#5F5F5F"
AMARILLO = "#FFDE59"
VERDE = "#2E7D32"
ROJO = "#B3261E"
INACTIVO = "#D8D5CC"

LETRA = "Segoe UI"


def cargar_imagen(nombre, ancho, alto):
    """Abre un recurso y lo ajusta al espacio sin deformarlo."""
    with Image.open(RECURSOS / nombre) as imagen:
        imagen = imagen.convert("RGBA")
    escala = min(ancho / imagen.width, alto / imagen.height)
    medida = (max(1, round(imagen.width * escala)), max(1, round(imagen.height * escala)))
    return ImageTk.PhotoImage(imagen.resize(medida, Image.Resampling.LANCZOS))


class Boton(tk.Label):
    """Botón de color uniforme: macOS ignora el fondo de tk.Button."""

    def __init__(self, padre, texto="", accion=None, fondo=VERDE, color="white", tamano=13, **kw):
        kw.setdefault("padx", 20)
        kw.setdefault("pady", 10)
        super().__init__(
            padre, text=texto, bg=fondo, fg=color, font=(LETRA, tamano, "bold"),
            cursor="hand2", takefocus=1, highlightthickness=2,
            highlightbackground=fondo, highlightcolor=TEXTO, **kw,
        )
        self._accion, self._fondo, self._color = accion, fondo, color
        self._activo = True
        for evento in ("<Button-1>", "<Return>", "<space>"):
            self.bind(evento, self._pulsar)

    def _pulsar(self, _evento):
        if self._activo and self._accion:
            self._accion()

    def activar(self, activo):
        self._activo = activo
        fondo = self._fondo if activo else INACTIVO
        self.config(
            bg=fondo, highlightbackground=fondo, fg=self._color if activo else SUAVE,
            cursor="hand2" if activo else "arrow", takefocus=int(activo),
        )


class VistaCamara(tk.Canvas):
    """Muestra el video y mensajes encima de un recuadro oscuro."""

    def __init__(self, padre, ancho, alto):
        super().__init__(padre, width=ancho, height=alto, bg="#1C1C1C", highlightthickness=0)
        self._medida = (ancho, alto)
        self._foto = None

    def mensaje(self, texto):
        ancho, alto = self._medida
        self.delete("all")
        self.create_text(
            ancho / 2, alto / 2, text=texto, fill="white", width=ancho - 60,
            font=(LETRA, 14), justify="center",
        )

    def mostrar(self, matriz):
        ancho, alto = self._medida
        imagen = Image.fromarray(matriz)
        imagen.thumbnail((ancho, alto))
        self._foto = ImageTk.PhotoImage(imagen)
        self.delete("all")
        self.create_image(ancho / 2, alto / 2, image=self._foto)
