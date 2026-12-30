"""Ventana única de la aplicación: menú a la izquierda, pantalla a la derecha."""

import sys
import tkinter as tk

from PIL import Image, ImageTk

from ..config import RECURSOS
from ..progreso import Progreso
from . import pantallas
from .componentes import FONDO, LETRA, MENU, MENU_ACTIVO, cargar_imagen

ANCHO, ALTO = 1100, 700

OPCIONES = {
    "Aprender": pantallas.Inicio,
    "Practicar": pantallas.PracticaLibre,
    "Abecedario": pantallas.Abecedario,
    "Clasificación": pantallas.Clasificacion,
    "Perfil": pantallas.Perfil,
}


class App(tk.Tk):
    def __init__(self, camara=0):
        super().__init__(className="Comuniquemonos")
        self.fuente_camara = camara
        self.progreso = Progreso()
        self.pantalla = None
        self.title("Comuniquémonos Beta")
        self.config(bg=FONDO)
        self.resizable(False, False)
        x = max((self.winfo_screenwidth() - ANCHO) // 2, 0)
        y = max((self.winfo_screenheight() - ALTO) // 2 - 30, 0)
        self.geometry(f"{ANCHO}x{ALTO}+{x}+{y}")
        self._poner_icono()

        self._crear_menu()
        self.contenido = tk.Frame(self, bg=FONDO)
        self.contenido.pack(side="right", fill="both", expand=True)
        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.mostrar(pantallas.Entrada)

    def _poner_icono(self):
        ruta = RECURSOS / "icono.ico"
        if sys.platform == "win32":
            self.iconbitmap(default=str(ruta))
        else:
            with Image.open(ruta) as icono:
                self._icono = ImageTk.PhotoImage(icono.convert("RGBA"))
            self.iconphoto(True, self._icono)

    def _crear_menu(self):
        self.menu = tk.Frame(self, bg=MENU, width=240)
        self.menu.pack_propagate(False)
        self._logo = cargar_imagen("logo.png", 200, 60)
        tk.Label(self.menu, image=self._logo, bg=MENU).pack(pady=(36, 30))
        self._botones = {}
        for texto, clase in OPCIONES.items():
            boton = tk.Label(
                self.menu, text=texto, bg=MENU, fg="white", font=(LETRA, 13), anchor="w",
                padx=20, pady=11, cursor="hand2", takefocus=1, highlightthickness=1,
                highlightbackground=MENU, highlightcolor="white",
            )
            for evento in ("<Button-1>", "<Return>", "<space>"):
                boton.bind(evento, lambda _e, c=clase: self.mostrar(c))
            boton.pack(fill="x", padx=14, pady=3)
            self._botones[clase] = boton

    def mostrar(self, clase, **opciones):
        """Cierra la pantalla actual y abre otra."""
        if self.pantalla:
            self.pantalla.al_salir()
            self.pantalla.destroy()
        if clase is pantallas.Entrada:
            self.menu.pack_forget()
        else:
            self.menu.pack(side="left", fill="y", before=self.contenido)
        for destino, boton in self._botones.items():
            activo = destino is clase.seccion_menu(pantallas)
            boton.config(bg=MENU_ACTIVO if activo else MENU)
        self.pantalla = clase(self.contenido, self, **opciones)
        self.pantalla.pack(fill="both", expand=True)

    def cerrar(self):
        if self.pantalla:
            self.pantalla.al_salir(esperar=2)
        self.destroy()
