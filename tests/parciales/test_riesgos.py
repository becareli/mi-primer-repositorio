"""Pruebas PARCIALES de la matriz de riesgos (riesgos.py, Bloque 43): solo la estructura, sin ejecutar evidencia.

La evidencia de cada riesgo se ejecuta con verificar_riesgos.py.
"""
import riesgos
import verificar_riesgos as vr


def test_categorias_en_sus_bordes():
    assert [riesgos.categoria(v) for v in (3, 4, 8, 9, 14, 15)] == ["BAJO", "MEDIO", "MEDIO", "ALTO", "ALTO", "CRITICO"]


def test_la_matriz_esta_completa_y_es_coherente():
    assert vr.estructura(riesgos.RIESGOS)[0]
    assert vr.residual_coherente(riesgos.RIESGOS)[0]
    assert vr.supervision(riesgos.RIESGOS)[0]
    assert vr.limites_declarados(riesgos.RIESGOS)[0]


def test_un_riesgo_aceptado_no_baja_su_valor():
    for r in riesgos.RIESGOS:
        if r["estado"] == "aceptada":
            assert riesgos.residual(r) == riesgos.inherente(r)


def test_el_registro_corresponde_a_la_matriz():
    assert vr.registro_vigente()[0]
