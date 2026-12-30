"""Progreso de cada perfil, guardado en un archivo JSON local."""

import json
import os

from .config import DATOS_USUARIO, VOCALES


class Progreso:
    def __init__(self, ruta=None):
        self.ruta = ruta or DATOS_USUARIO / "progreso.json"
        self.ultimo = ""
        self.perfiles = {}
        self._leer()

    def _leer(self):
        try:
            datos = json.loads(self.ruta.read_text(encoding="utf-8"))
            self.ultimo = str(datos["ultimo"])
            self.perfiles = {
                str(nombre): {
                    "vocales": [v for v in VOCALES if v in p["vocales"]],
                    "aciertos": int(p["aciertos"]),
                }
                for nombre, p in datos["perfiles"].items()
            }
        except FileNotFoundError:
            pass
        except (ValueError, KeyError, TypeError, AttributeError):
            # Archivo dañado: se aparta en vez de borrarlo y se empieza de cero.
            self.ultimo, self.perfiles = "", {}
            os.replace(self.ruta, self.ruta.with_suffix(".danado.json"))

    def _guardar(self):
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        temporal = self.ruta.with_suffix(".tmp")
        datos = {"ultimo": self.ultimo, "perfiles": self.perfiles}
        temporal.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(temporal, self.ruta)

    def entrar(self, nombre):
        """Abre el perfil con ese nombre y lo crea si no existe."""
        nombre = " ".join(nombre.split())
        if not nombre:
            raise ValueError("El nombre no puede estar vacío")
        self.perfiles.setdefault(nombre, {"vocales": [], "aciertos": 0})
        self.ultimo = nombre
        self._guardar()

    @property
    def actual(self):
        return self.perfiles[self.ultimo]

    def registrar_acierto(self, vocal):
        if vocal not in self.actual["vocales"]:
            self.actual["vocales"].append(vocal)
        self.actual["aciertos"] += 1
        self._guardar()

    @property
    def leccion_completa(self):
        return set(self.actual["vocales"]) == set(VOCALES)

    def clasificacion(self):
        """Perfiles de este equipo: primero más vocales, luego más aciertos."""
        filas = [(n, len(p["vocales"]), p["aciertos"]) for n, p in self.perfiles.items()]
        return sorted(filas, key=lambda f: (-f[1], -f[2], f[0].lower()))
