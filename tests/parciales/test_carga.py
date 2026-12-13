"""Pruebas PARCIALES de la calculadora de carga de ocupacion (src/carga_ocupacion.py).

Es la pieza mas importante del embudo: decide si un proyecto necesita informe favorable.
Funcion pura (entra destino y metros, sale un numero): no hay nada que simular.
"""
import pytest

import servicio  # noqa: F401  (pone src/ en la ruta de busqueda)
from carga_ocupacion import calcular_carga, es_edificio_uso_publico


def test_oficinas_1500_m2_son_150_personas():
    assert calcular_carga("oficinas", 1500) == pytest.approx(150)


def test_exactamente_100_personas_no_es_uso_publico():
    assert es_edificio_uso_publico(100) is False


def test_mas_de_100_personas_si_es_uso_publico():
    assert es_edificio_uso_publico(100.01) is True


def test_un_destino_desconocido_se_rechaza_con_error_claro():
    with pytest.raises(ValueError):
        calcular_carga("destino_inventado", 100)


def test_una_superficie_cero_o_negativa_se_rechaza():
    for m2 in (0, -5):
        with pytest.raises(ValueError):
            calcular_carga("oficinas", m2)


def test_contrato_la_carga_es_numero_y_la_decision_es_booleana():
    """Forma: numero para la carga, bool para la decision, sin importar el valor."""
    carga = calcular_carga("oficinas", 800)
    assert isinstance(carga, (int, float)) and not isinstance(carga, bool)
    assert isinstance(es_edificio_uso_publico(carga), bool)


def test_una_vivienda_con_mas_de_100_personas_no_es_uso_publico():
    from carga_ocupacion import carga_de_equipamiento
    assert calcular_carga("vivienda_hasta_60", 3000) == pytest.approx(200)
    assert es_edificio_uso_publico(carga_de_equipamiento([("vivienda_hasta_60", 3000)])) is False


def test_en_un_proyecto_mixto_solo_cuenta_el_equipamiento():
    from carga_ocupacion import carga_de_equipamiento
    sectores = [("vivienda_hasta_60", 3000), ("oficinas", 1010)]
    assert carga_de_equipamiento(sectores) == pytest.approx(101)
    assert es_edificio_uso_publico(carga_de_equipamiento(sectores)) is True
