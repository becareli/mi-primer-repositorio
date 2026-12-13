"""Pruebas PARCIALES de `precalificar` (RF-03, el corazon del embudo gratuito).

Usa la calculadora REAL (es pura, rapida y determinista): lo que se ensaya es que la
decision "uso publico -> informe obligatorio" y las sumas salgan bien. Los sectores se
simulan con objetos simples; no hay HTTP.
"""
from types import SimpleNamespace

from servicio import logica


def sector(destino, m2):
    return SimpleNamespace(destino=destino, superficie_m2=m2)


def test_oficinas_1500_m2_exigen_informe():
    r = logica.precalificar([sector("oficinas", 1500)])
    assert r["carga_total"] == 150 and r["uso_publico"] is True and r["informe_obligatorio"] is True


def test_oficinas_1000_m2_no_superan_el_umbral():
    r = logica.precalificar([sector("oficinas", 1000)])
    assert r["uso_publico"] is False and r["informe_obligatorio"] is False


def test_suma_la_carga_de_varios_sectores():
    r = logica.precalificar([sector("oficinas", 600), sector("oficinas", 600)])
    assert r["carga_total"] == 120 and len(r["detalle"]) == 2


def test_siempre_incluye_la_advertencia_orientativa():
    r = logica.precalificar([sector("oficinas", 100)])
    assert r["advertencia"] == logica.ADVERTENCIA_EQUIPAMIENTO


def test_contrato_las_claves_de_la_respuesta_no_cambian():
    """Forma: mismas claves y tipos con una carga alta o baja (la API y la interfaz dependen de ellas)."""
    for m2 in (50, 5000):
        r = logica.precalificar([sector("oficinas", m2)])
        assert set(r) == {"carga_total", "uso_publico", "informe_obligatorio", "detalle", "advertencia"}
        assert isinstance(r["uso_publico"], bool) and isinstance(r["informe_obligatorio"], bool)
        assert set(r["detalle"][0]) == {"destino", "superficie_m2", "carga"}


def test_la_vivienda_no_hace_uso_publico_por_el_servicio():
    from servicio import logica
    from servicio.esquemas import Sector
    r = logica.precalificar([Sector(destino="vivienda_hasta_60", superficie_m2=3000)])
    assert r["carga_total"] == 200 and r["uso_publico"] is False and r["informe_obligatorio"] is False
