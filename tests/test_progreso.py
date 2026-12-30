import pytest

from comuniquemonos.config import VOCALES
from comuniquemonos.progreso import Progreso


def test_progreso_persiste(tmp_path):
    ruta = tmp_path / "progreso.json"
    p = Progreso(ruta)
    p.entrar("  Ana   María ")
    for vocal in VOCALES:
        assert not p.leccion_completa
        p.registrar_acierto(vocal)
    p.registrar_acierto("A")
    otra = Progreso(ruta)
    assert otra.ultimo == "Ana María"
    assert otra.leccion_completa
    assert otra.actual["aciertos"] == 6


def test_nombre_vacio(tmp_path):
    with pytest.raises(ValueError):
        Progreso(tmp_path / "p.json").entrar("   ")


@pytest.mark.parametrize("contenido", ["{roto", "[]", '{"ultimo": "x", "perfiles": {"x": 3}}'])
def test_archivo_danado_se_aparta(tmp_path, contenido):
    ruta = tmp_path / "progreso.json"
    ruta.write_text(contenido, encoding="utf-8")
    p = Progreso(ruta)
    assert p.perfiles == {}
    assert (tmp_path / "progreso.danado.json").read_text(encoding="utf-8") == contenido


def test_clasificacion(tmp_path):
    p = Progreso(tmp_path / "p.json")
    p.entrar("Ana")
    p.registrar_acierto("A")
    p.registrar_acierto("A")
    p.entrar("Beto")
    p.registrar_acierto("A")
    p.registrar_acierto("E")
    assert [f[0] for f in p.clasificacion()] == ["Beto", "Ana"]
