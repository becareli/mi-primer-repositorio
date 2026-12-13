"""Pruebas del medidor del guion: cada regla parte del guion real y se le provoca un fallo."""
import re

import medir_guion as m

TEXTO = m.GUION.read_text(encoding="utf-8")
DICE = int(re.search(r"(\d+)\s+pruebas", TEXTO).group(1))


def test_el_guion_del_proyecto_cumple_las_reglas_baratas():
    for regla in (m.secciones_y_tiempo, m.palabras_por_seccion, m.identificadores, m.riesgos_mayores,
                  m.tecnologias, m.diapositivas, m.demo_coincide, m.pendientes_y_secretos):
        ok, evidencia = regla(TEXTO)
        assert ok, evidencia


def test_una_seccion_que_no_cabe_en_su_tiempo_falla():
    largo = TEXTO.replace("## 2. Arquitectura", "Otra frase de relleno. " * 12 + "\n\n## 2. Arquitectura")
    ok, evidencia = m.palabras_por_seccion(largo)
    assert not ok
    assert "problema" in evidencia


def test_un_tiempo_que_no_suma_ocho_falla():
    ok, evidencia = m.secciones_y_tiempo(TEXTO.replace("## 2. Arquitectura (2 min)", "## 2. Arquitectura (3 min)"))
    assert not ok
    assert "9" in evidencia


def test_una_seccion_fuera_de_orden_falla():
    a = TEXTO.index("## 4. Demo")
    b = TEXTO.index("## 5. Cierre")
    c = TEXTO.index("## Diapositivas")
    desordenado = TEXTO[:a] + TEXTO[b:c] + TEXTO[a:b] + TEXTO[c:]
    ok, evidencia = m.secciones_y_tiempo(desordenado)
    assert not ok
    assert "orden" in evidencia


def test_un_identificador_inventado_falla():
    ok, evidencia = m.identificadores(TEXTO.replace("(D-07)", "(D-08)"))
    assert not ok
    assert "D-08 no existe" in evidencia


def test_callar_un_riesgo_mayor_falla():
    ok, evidencia = m.riesgos_mayores(TEXTO.replace("R-06", "R-02"))
    assert not ok
    assert "R-06" in evidencia


def test_ped_1001_no_se_confunde_con_un_identificador():
    assert m.citados("pedido PED-1001 y CA-02") == set()


def test_una_cifra_vieja_falla(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE + 1)
    ok, evidencia = m.cifras(TEXTO)
    assert not ok
    assert f"dice {DICE} pruebas y hay {DICE + 1}" in evidencia


def test_las_cifras_vigentes_pasan(monkeypatch):
    monkeypatch.setattr(m, "pruebas_que_pasan", lambda: DICE)
    ok, evidencia = m.cifras(TEXTO)
    assert ok, evidencia


def test_un_guion_sin_cifras_no_pasa_en_vacio():
    ok, _ = m.cifras("Un guion sin numeros.")
    assert not ok


def test_una_tecnologia_que_no_esta_falla():
    ok, evidencia = m.tecnologias(TEXTO + "\nEl indice vive en Redis.\n")
    assert not ok
    assert "Redis" in evidencia


def test_demasiadas_diapositivas_fallan():
    filas = "".join(f"| {n} | Cierre | Otra |\n" for n in range(7, 10))
    ok, evidencia = m.diapositivas(TEXTO.rstrip("\n") + "\n" + filas)
    assert not ok
    assert "9 diapositivas" in evidencia


def test_un_paso_que_no_coincide_con_la_demo_falla():
    ok, evidencia = m.demo_coincide(TEXTO.replace("- PASO-2 ", "- PASO-2 Otra cosa "))
    assert not ok
    assert "PASO-2" in evidencia


def test_un_paso_de_menos_falla():
    sin = re.sub(r"^- PASO-7 .+\n", "", TEXTO, flags=re.M)
    ok, evidencia = m.demo_coincide(sin)
    assert not ok
    assert "6 pasos" in evidencia


def test_un_guion_sin_pasos_falla():
    sin = re.sub(r"^- PASO-\d+ .+\n", "", TEXTO, flags=re.M)
    ok, _ = m.demo_coincide(sin)
    assert not ok


def test_un_pendiente_falla():
    ok, _ = m.pendientes_y_secretos(TEXTO + "\n[COMPLETAR] algo\n")
    assert not ok
