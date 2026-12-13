"""Pruebas del ensayo de la demo, sin arrancar ningun servicio."""
import ensayo_demo as e

PASO = e.PASOS[0]


def test_un_paso_con_la_respuesta_esperada_pasa():
    ok, _ = e.evaluar(PASO, 200, '{"estado":"ok","modelo_activo":"simulado"}', 0.1)
    assert ok


def test_un_estado_distinto_falla():
    ok, evidencia = e.evaluar(PASO, 503, '{"modelo_activo":"simulado"}', 0.1)
    assert not ok
    assert "503" in evidencia


def test_un_texto_ausente_falla():
    ok, evidencia = e.evaluar(PASO, 200, '{"estado":"ok"}', 0.1)
    assert not ok
    assert "no contiene" in evidencia


def test_una_respuesta_lenta_falla():
    ok, evidencia = e.evaluar(PASO, 200, '{"modelo_activo":"simulado"}', e.TOPE_DE_RESPUESTA + 1)
    assert not ok
    assert "tardo" in evidencia


def test_si_el_servicio_no_arranca_ningun_paso_pasa_en_vacio():
    resultados, _, _, _ = e.ensayar({"con_modelo": None, "sin_modelo": None})
    assert len(resultados) == len(e.PASOS)
    assert not any(ok for _, _, ok, _ in resultados)


def test_hablar_mas_de_la_cuenta_no_cabe():
    ok, _ = e.tiempo(habla=70, servicio=0.0)
    assert not ok
    ok, _ = e.tiempo(habla=40, servicio=0.0)
    assert ok


def test_la_aprobacion_usa_el_folio_del_paso_anterior():
    paso = next(p for p in e.PASOS if "folio_de" in p)
    peticion = e.preparar(paso, {paso["folio_de"]: "trace-abcdef12"})
    assert peticion["json"]["trace_id"] == "trace-abcdef12"
    assert paso["peticion"]["json"]["trace_id"] == "{folio}"  # el original no se toca


def test_el_respaldo_no_depende_del_folio():
    a = e.documento([[200, '{"trace_id":"trace-1a2b3c4d"}']] * len(e.PASOS))
    assert "Huella del respaldo" in a
    assert e.huella([[200, "x"]]) != e.huella([[200, "y"]])
