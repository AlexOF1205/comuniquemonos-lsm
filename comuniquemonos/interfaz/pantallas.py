"""Todas las pantallas de la aplicación."""

import tkinter as tk

from ..config import FOTOGRAMAS_SOSTENIDOS, VOCALES
from ..vision.camara import Camara, Sostenido
from .componentes import (
    AMARILLO,
    FONDO,
    INACTIVO,
    LETRA,
    ROJO,
    SUAVE,
    TARJETA,
    TEXTO,
    VERDE,
    Boton,
    VistaCamara,
    cargar_imagen,
)

DESCRIPCIONES = {
    "A": "Puño cerrado con el pulgar extendido a un lado.",
    "E": "Dedos curvados hacia la palma.",
    "I": "Meñique levantado y los demás dedos cerrados.",
    "O": "Dedos y pulgar unidos formando un círculo.",
    "U": "Índice y medio juntos y levantados, los demás doblados.",
}


class Pantalla(tk.Frame):
    seccion = None  # nombre de la clase que se marca en el menú; None es ella misma

    def __init__(self, padre, app):
        super().__init__(padre, bg=FONDO)
        self.app = app
        self.imagenes = []  # Tk borra las imágenes si nadie guarda la referencia

    @classmethod
    def seccion_menu(cls, modulo):
        return getattr(modulo, cls.seccion) if cls.seccion else cls

    def al_salir(self, esperar=0):
        """Libera lo que use la pantalla antes de cerrarla."""

    def imagen(self, nombre, ancho, alto):
        foto = cargar_imagen(nombre, ancho, alto)
        self.imagenes.append(foto)
        return foto

    def titulo(self, texto, detalle=""):
        tk.Label(self, text=texto, bg=FONDO, fg=TEXTO, font=(LETRA, 26, "bold")).pack(pady=(30, 4))
        if detalle:
            tk.Label(
                self, text=detalle, bg=FONDO, fg=SUAVE, font=(LETRA, 12), wraplength=760
            ).pack()


class Entrada(Pantalla):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        caja = tk.Frame(self, bg=TARJETA, padx=60, pady=44)
        caja.place(relx=0.5, rely=0.5, anchor="center")
        tk.Label(caja, image=self.imagen("usuario.png", 100, 100), bg=TARJETA).pack()
        tk.Label(
            caja, text="¿Cómo te llamas?", bg=TARJETA, fg=TEXTO, font=(LETRA, 20, "bold")
        ).pack(pady=(16, 4))
        tk.Label(
            caja, text="Tu progreso se guarda solo en este equipo.",
            bg=TARJETA, fg=SUAVE, font=(LETRA, 11),
        ).pack()
        self.nombre = tk.StringVar(value=app.progreso.ultimo)
        campo = tk.Entry(
            caja, textvariable=self.nombre, font=(LETRA, 14), width=24, justify="center",
            bg="white", fg=TEXTO, insertbackground=TEXTO, relief="solid", bd=1,
        )
        campo.pack(pady=18, ipady=6)
        campo.bind("<Return>", lambda _e: self.entrar())
        campo.focus_set()
        self.aviso = tk.Label(caja, bg=TARJETA, fg=ROJO, font=(LETRA, 11))
        self.aviso.pack()
        Boton(caja, "Entrar", self.entrar, fondo=TEXTO).pack(pady=(8, 0))

    def entrar(self):
        try:
            self.app.progreso.entrar(self.nombre.get()[:30])
        except ValueError:
            self.aviso.config(text="Escribe tu nombre para continuar.")
            return
        self.app.mostrar(Inicio)


class Inicio(Pantalla):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        completa = app.progreso.leccion_completa
        logradas = len(app.progreso.actual["vocales"])

        cinta = tk.Frame(self, bg=AMARILLO, padx=28, pady=14)
        cinta.pack(fill="x", padx=60, pady=(28, 0))
        tk.Label(
            cinta, text="Clase 1, lección 1", bg=AMARILLO, fg=TEXTO, font=(LETRA, 11, "bold")
        ).pack(anchor="w")
        tk.Label(
            cinta, text="Aprendiendo las vocales", bg=AMARILLO, fg=TEXTO, font=(LETRA, 22, "bold")
        ).pack(anchor="w")
        estado = "Lección completada" if completa else f"{logradas} de {len(VOCALES)} vocales logradas"
        tk.Label(cinta, text=estado, bg=AMARILLO, fg=TEXTO, font=(LETRA, 11)).pack(anchor="w")

        camino = tk.Canvas(self, width=720, height=530, bg=FONDO, highlightthickness=0)
        camino.pack()
        puntos = [(480, 65), (360, 165), (240, 265), (360, 365), (480, 465)]
        camino.create_line(*puntos, fill=INACTIVO, width=8, dash=(2, 14), capstyle="round")
        actual = "moneda_completada.png" if completa else "moneda_disponible.png"
        moneda = self.imagen(actual, 116, 116)
        bloqueada = self.imagen("moneda_bloqueada.png", 96, 96)
        for i, (x, y) in enumerate(puntos):
            camino.create_image(
                x, y, image=bloqueada if i else moneda, tags="proxima" if i else "leccion"
            )
        camino.create_text(
            550, 65, text="Repasar" if completa else "Empezar", anchor="w", fill=TEXTO,
            font=(LETRA, 14, "bold"), tags="leccion",
        )
        self.aviso = camino.create_text(360, 520, fill=SUAVE, font=(LETRA, 11))
        camino.tag_bind("leccion", "<Button-1>", lambda _e: app.mostrar(Leccion))
        camino.tag_bind(
            "proxima", "<Button-1>",
            lambda _e: camino.itemconfig(self.aviso, text="Esta lección estará disponible pronto."),
        )
        camino.tag_bind("leccion", "<Enter>", lambda _e: camino.config(cursor="hand2"))
        camino.tag_bind("leccion", "<Leave>", lambda _e: camino.config(cursor=""))


class Leccion(Pantalla):
    seccion = "Inicio"

    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.titulo("Estas son las vocales", "Observa cada seña. Después la harás frente a la cámara.")
        fila = tk.Frame(self, bg=FONDO)
        fila.pack(pady=34)
        for vocal in VOCALES:
            tarjeta = tk.Frame(fila, bg=TARJETA, width=154, height=300)
            tarjeta.pack_propagate(False)
            tarjeta.pack(side="left", padx=5)
            foto = self.imagen(f"vocales/{vocal.lower()}.png", 154, 154)
            tk.Label(tarjeta, image=foto, bg=TARJETA, bd=0).pack()
            tk.Label(tarjeta, text=vocal, bg=TARJETA, fg=TEXTO, font=(LETRA, 20, "bold")).pack(pady=4)
            tk.Label(
                tarjeta, text=DESCRIPCIONES[vocal], bg=TARJETA, fg=TEXTO,
                font=(LETRA, 10), wraplength=138,
            ).pack()
        Boton(self, "Practicar con la cámara", lambda: app.mostrar(PracticaGuiada)).pack(pady=10)


class PantallaConCamara(Pantalla):
    """Abre la cámara y llama a `al_leer` con cada fotograma nuevo."""

    vista = None

    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.camara = None
        self._vigia = None
        self._ultima = 0

    def encender(self):
        self.apagar()
        self._ultima = 0
        self.vista.mensaje("Abriendo la cámara...\nLa primera vez puede tardar unos segundos.")
        self.camara = Camara(self.app.fuente_camara)
        self.camara.iniciar()
        self._revisar()

    def apagar(self, esperar=0):
        if self._vigia:
            self.after_cancel(self._vigia)
            self._vigia = None
        if self.camara:
            self.camara.detener(esperar)
            self.camara = None

    def al_salir(self, esperar=0):
        self.apagar(esperar)

    def _revisar(self):
        self._vigia = None
        if self.camara.error:
            mensaje = self.camara.error
            self.apagar()
            self.vista.mensaje(mensaje)
            self.al_fallar()
            return
        lectura = self.camara.lectura
        if lectura and lectura.numero != self._ultima:
            self._ultima = lectura.numero
            self.vista.mostrar(lectura.imagen)
            self.al_leer(lectura)
        self._vigia = self.after(30, self._revisar)

    def al_leer(self, lectura):
        raise NotImplementedError

    def al_fallar(self):
        """Se llama cuando la cámara no abre o deja de responder."""


class PracticaGuiada(PantallaConCamara):
    seccion = "Inicio"

    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.indice = 0
        self.lograda = False
        self.sostenido = Sostenido(FOTOGRAMAS_SOSTENIDOS)

        self.encabezado = tk.Label(self, bg=FONDO, fg=TEXTO, font=(LETRA, 24, "bold"))
        self.encabezado.pack(pady=(26, 8))
        pasos = tk.Frame(self, bg=FONDO)
        pasos.pack()
        self.pasos = []
        for vocal in VOCALES:
            paso = tk.Label(pasos, text=vocal, width=3, font=(LETRA, 14, "bold"), pady=5)
            paso.pack(side="left", padx=4)
            self.pasos.append(paso)

        centro = tk.Frame(self, bg=FONDO)
        centro.pack(pady=18)
        self.vista = VistaCamara(centro, 540, 405)
        self.vista.pack(side="left")
        lado = tk.Frame(centro, bg=TARJETA, width=236, height=405)
        lado.pack_propagate(False)
        lado.pack(side="left", padx=(16, 0))
        self.ejemplos = [self.imagen(f"vocales/{v.lower()}.png", 236, 236) for v in VOCALES]
        self.ejemplo = tk.Label(lado, bg=TARJETA, bd=0)
        self.ejemplo.pack()
        self.descripcion = tk.Label(lado, bg=TARJETA, fg=TEXTO, font=(LETRA, 12), wraplength=205)
        self.descripcion.pack(pady=16)

        self.estado = tk.Label(self, bg=FONDO, font=(LETRA, 14, "bold"))
        self.estado.pack()
        self.barra = tk.Canvas(self, width=540, height=10, bg=INACTIVO, highlightthickness=0)
        self.barra.pack(pady=8)
        self.boton = Boton(self, "Siguiente", self.siguiente)
        self.boton.pack()
        self.preparar()
        self.encender()

    @property
    def vocal(self):
        return VOCALES[self.indice]

    def preparar(self):
        self.lograda = False
        self.sostenido = Sostenido(FOTOGRAMAS_SOSTENIDOS)
        self.encabezado.config(text=f"Haz la seña de la letra {self.vocal}")
        self.ejemplo.config(image=self.ejemplos[self.indice])
        self.descripcion.config(text=DESCRIPCIONES[self.vocal])
        self.boton.config(text="Siguiente")
        self.boton.activar(False)
        self.pintar("Muestra tu mano a la cámara", SUAVE)

    def pintar(self, texto, color):
        self.estado.config(text=texto, fg=color)
        self.barra.delete("all")
        self.barra.create_rectangle(0, 0, 540 * self.sostenido.avance, 10, fill=VERDE, width=0)
        for i, paso in enumerate(self.pasos):
            if i < self.indice or (i == self.indice and self.lograda):
                paso.config(bg=VERDE, fg="white")
            elif i == self.indice:
                paso.config(bg=AMARILLO, fg=TEXTO)
            else:
                paso.config(bg=INACTIVO, fg=SUAVE)

    def al_leer(self, lectura):
        if self.lograda:
            return
        if self.sostenido.agregar(lectura.letra == self.vocal):
            self.lograda = True
            self.app.progreso.registrar_acierto(self.vocal)
            ultima = self.indice == len(VOCALES) - 1
            self.boton.config(text="Terminar" if ultima else "Siguiente")
            self.boton.activar(True)
            self.pintar("¡Correcto!", VERDE)
        elif self.sostenido.cuenta:
            self.pintar("Muy bien, mantén la seña...", VERDE)
        elif lectura.letra:
            self.pintar(f"Parece una {lectura.letra}. Compara con el ejemplo.", TEXTO)
        elif lectura.hay_mano:
            self.pintar("Veo tu mano. Ajusta los dedos como en el ejemplo.", TEXTO)
        else:
            self.pintar("Muestra tu mano a la cámara", SUAVE)

    def al_fallar(self):
        self.estado.config(text="La cámara no está disponible", fg=ROJO)
        if not self.lograda:
            self.boton.config(text="Reintentar")
            self.boton.activar(True)

    def siguiente(self):
        if not self.lograda:  # el botón dice "Reintentar"
            self.preparar()
            self.encender()
        elif self.indice == len(VOCALES) - 1:
            self.app.mostrar(Inicio)
        else:
            self.indice += 1
            self.preparar()
            if not self.camara:
                self.encender()


class PracticaLibre(PantallaConCamara):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.titulo("Practicar", "Haz cualquier vocal y mira qué letra reconoce la cámara.")
        self.vista = VistaCamara(self, 560, 420)
        self.vista.mensaje("La cámara está apagada")
        self.vista.pack(pady=16)
        self.letra = tk.Label(self, bg=FONDO, fg=TEXTO, font=(LETRA, 18, "bold"))
        self.letra.pack()
        self.boton = Boton(self, "Encender cámara", self.alternar)
        self.boton.pack(pady=8)

    def alternar(self):
        if self.camara:
            self.apagar()
            self.vista.mensaje("La cámara está apagada")
            self.al_fallar()
        else:
            self.boton.config(text="Apagar cámara")
            self.encender()

    def al_leer(self, lectura):
        if lectura.letra:
            self.letra.config(text=f"Letra {lectura.letra}  ({lectura.confianza:.0%})", fg=VERDE)
        elif lectura.hay_mano:
            self.letra.config(text="No reconozco esa seña", fg=SUAVE)
        else:
            self.letra.config(text="Muestra tu mano a la cámara", fg=SUAVE)

    def al_fallar(self):
        self.letra.config(text="")
        self.boton.config(text="Encender cámara")


class Abecedario(Pantalla):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.titulo("Abecedario")
        tk.Label(self, image=self.imagen("abecedario.jpg", 570, 570), bd=0).pack(pady=12)


class Clasificacion(Pantalla):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        self.titulo("Clasificación", "Perfiles guardados en este equipo.")
        tabla = tk.Frame(self, bg=TARJETA, padx=30, pady=20)
        tabla.pack(pady=26)
        filas = [("", "Nombre", "Vocales", "Aciertos")]
        for i, (nombre, vocales, aciertos) in enumerate(app.progreso.clasificacion()[:10], 1):
            filas.append((i, nombre, f"{vocales} de {len(VOCALES)}", aciertos))
        for f, fila in enumerate(filas):
            propia = f and fila[1] == app.progreso.ultimo
            for c, valor in enumerate(fila):
                tk.Label(
                    tabla, text=valor, bg=AMARILLO if propia else TARJETA,
                    fg=TEXTO if f else SUAVE, font=(LETRA, 13 if f else 11), pady=7,
                    width=(4, 30, 10, 10)[c], anchor="w" if c == 1 else "center",
                ).grid(row=f, column=c, sticky="ew")


class Perfil(Pantalla):
    def __init__(self, padre, app):
        super().__init__(padre, app)
        datos = app.progreso.actual
        tk.Label(self, image=self.imagen("usuario.png", 110, 110), bg=FONDO).pack(pady=(50, 0))
        self.titulo(app.progreso.ultimo, f"Señas correctas en total: {datos['aciertos']}")
        fila = tk.Frame(self, bg=FONDO)
        fila.pack(pady=30)
        for vocal in VOCALES:
            lograda = vocal in datos["vocales"]
            tk.Label(
                fila, text=vocal, width=3, pady=12, font=(LETRA, 24, "bold"),
                bg=VERDE if lograda else INACTIVO, fg="white" if lograda else SUAVE,
            ).pack(side="left", padx=6)
        Boton(self, "Cambiar de perfil", lambda: app.mostrar(Entrada), fondo=TEXTO).pack(pady=10)
