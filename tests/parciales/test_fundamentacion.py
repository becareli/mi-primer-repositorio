"""Pruebas PARCIALES del inspector de fundamentacion (servicio/fundamentacion.py, Bloque 43).

Idea de obra: se ensaya el inspector solo, con trozos de norma de mentira, sin modelo ni red.
"""
from pathlib import Path

from alucinaciones import SONDAS
from servicio.fundamentacion import problemas_de_respaldo

SIN = "No encuentro respaldo."
NORMA = "OGUC art. 4.2.4: para oficinas se calcula una persona cada 10 m2 de superficie util."


def codigos(respuesta, fragmentos=(NORMA,)):
    return [c for c, _ in problemas_de_respaldo(respuesta, list(fragmentos), SIN)]


def test_respuesta_respaldada_no_levanta_nada():
    assert codigos("Segun [1], en oficinas se calcula una persona cada 10 m2.") == []


def test_cifra_inventada():
    assert codigos("Segun [1], se calcula una persona cada 873 m2.") == ["cifra_inventada"]


def test_fuente_inventada():
    assert "fuente_inventada" in codigos("Segun [1], lo regula la DDU 456.")


def test_norma_citada_con_otra_forma_de_escribirse_no_es_inventada():
    assert codigos("Segun [1], el articulo esta en OGUC 4.2.4.") == []


def test_cita_a_un_trozo_que_no_existe():
    assert codigos("Segun [1] y [6], se calcula una persona cada 10 m2.") == ["sin_respaldo"]


def test_sin_contexto_es_sin_respaldo():
    assert "sin_respaldo" in codigos("Segun [1], todo es posible.", fragmentos=())


def test_el_texto_de_no_encuentro_no_se_revisa_a_si_mismo():
    assert problemas_de_respaldo(SIN, [], SIN) == []


def test_limite_no_ve_una_cifra_escrita_con_letras():
    # LIMITACION DECLARADA (H-05): "ochenta" no es un numero para una regla de digitos
    assert codigos("Segun [1], se calcula una persona cada ochenta m2.") == []


def test_las_sondas_se_comportan_como_dicen():
    for sonda in SONDAS:
        vistos = codigos(sonda["respuesta"], sonda["fragmentos"])
        if "decision" in sonda:
            assert sonda["tipo"] not in vistos, sonda["id"]
        else:
            assert sonda["tipo"] in vistos, sonda["id"]


def test_lo_inventado_por_las_sondas_no_existe_en_el_corpus():
    """Si la cifra o la norma inventada estuviera en el corpus, el servicio podria respaldarla por azar."""
    corpus = " ".join(p.read_text(encoding="utf-8") for p in Path("corpus").glob("*.md"))
    assert "873" not in corpus
    assert "DDU 4.2.4" not in corpus
    assert "[6]" not in corpus
