"""Pruebas del verificador del Gate 3 con resultados inventados: no ejecutan ninguna fuente."""
from pathlib import Path

import rubrica_gate3 as r
import verificar_gate3 as g


def perfectos():
    return {f: (5, 5) for f in g.FUENTES}


def test_los_pesos_suman_cien():
    assert sum(c["peso"] for c in r.CRITERIOS) == 100


def test_toda_fuente_de_la_rubrica_tiene_comando_y_viceversa():
    usadas = {f for c in r.CRITERIOS for f in c["fuentes"]}
    usadas |= {f for nc in r.NO_COMPENSABLES for f in nc["fuentes"]}
    assert usadas == set(g.FUENTES)


def test_cada_comando_apunta_a_un_archivo_que_existe():
    for orden, _ in g.FUENTES.values():
        archivos = [a for a in orden[1:] if a.endswith(".py")]
        assert all(Path(a).is_file() for a in archivos), archivos


def test_todo_perfecto_da_cien():
    assert sum(p for _, p, _ in g.puntuar(perfectos())) == 100


def test_una_fuente_a_medias_resta_solo_su_parte():
    resultados = perfectos()
    resultados["readme"] = (4, 8)
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 5 * (0.5 + 1) / 2
    assert por_id["C1"] == 10


def test_un_criterio_sin_evidencia_vale_cero():
    resultados = {f: v for f, v in perfectos().items() if f not in ("readme", "transferencia")}
    por_id = {c["id"]: p for c, p, _ in g.puntuar(resultados)}
    assert por_id["C7"] == 0


def test_un_secreto_expuesto_no_se_compensa_con_el_resto():
    resultados = perfectos()
    resultados["secretos"] = (4, 5)
    fallan = g.no_compensables_que_fallan(resultados)
    assert [nc["id"] for nc, _ in fallan] == ["NC-4"]
    assert g.decidir(95.0, fallan, [])[0] == "NO APRUEBA"


def test_sin_evidencia_de_un_no_compensable_tambien_falla():
    resultados = perfectos()
    del resultados["secretos"]
    fallan = g.no_compensables_que_fallan(resultados)
    assert "sin evidencia" in fallan[0][1]
    assert "NC-3" not in [nc["id"] for nc, _ in fallan]  # lo confirma el evaluador
    assert [i for i, _ in g.confirma_el_evaluador()] == ["NC-3", "NC-4"]


def test_sin_docker_el_resultado_es_provisional():
    assert g.decidir(100.0, [], ["stack"])[0] == "PROVISIONAL"
    assert g.decidir(59.9, [], [])[0] == "NO APRUEBA"
    assert g.decidir(60.0, [], [])[0] == "APRUEBA"


def test_la_nota_usa_la_exigencia_de_sesenta():
    assert g.nota(60) == 4.0
    assert g.nota(100) == 7.0
    assert round(g.nota(80), 1) == 5.5


def test_leer_cifras_entiende_cada_formato():
    assert g.leer_cifras("8 de 8 comprobaciones cumplidas", 0) == (8, 8)
    assert g.leer_cifras("8 de 8 comprobaciones cumplidas", 1) == (8, 9)
    assert g.leer_cifras("2 failed, 176 passed", 1, es_pytest=True) == (176, 178)
    assert g.leer_cifras("sin cuenta", 0) == (1, 1)
    assert g.leer_cifras("sin cuenta", 3) == (0, 1)


def test_la_causa_es_la_primera_falla():
    salida = "PASA  X-1 algo\nFALLA X-2 cifras -> dice 1\n      y hay 2\nFALLA X-3 otra"
    assert g.primera_causa(salida, 1) == "X-2 cifras -> dice 1 y hay 2"


def test_lo_omitido_queda_pendiente_y_no_aprueba():
    assert g.OMITIDAS.findall("7 de 9 comprobaciones cumplidas (2 omitidas, 0 fallidas)") == ["2"]
    assert g.decidir(100.0, [], ["servicio (2 con el modelo real)"])[0] == "PROVISIONAL"
