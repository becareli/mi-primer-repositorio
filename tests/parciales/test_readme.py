"""Pruebas del verificador del README: reciben texto y devuelven (ok, evidencia), sin ejecutar nada mas."""
import verificar_readme as v
import contar_friccion as c

BASE = """# Proyecto

## Requisitos
x
## Instalación
x
## Configuración
x
## Cómo arrancar
x
## Cómo comprobar
x
## Pruebas
x
## Decisiones técnicas
x
## Limitaciones
x
## Estructura del repositorio
x
## Problemas frecuentes
x
"""


def test_secciones_completas_pasan():
    ok, _ = v.secciones_presentes(BASE)
    assert ok


def test_secciones_dice_cuales_faltan():
    texto = BASE.replace("## Decisiones técnicas\nx\n", "")
    ok, evidencia = v.secciones_presentes(texto)
    assert not ok
    assert "Decisiones" in evidencia


def test_normal_ignora_tildes_y_mayusculas():
    assert v.normal("Cómo ARRANCAR") == "como arrancar"


def test_ruta_inexistente_se_nombra():
    ok, evidencia = v.rutas_validas("Mira `docs/no_existe.md`.")
    assert not ok
    assert "docs/no_existe.md" in evidencia


def test_sin_rutas_no_pasa_en_vacio():
    ok, _ = v.rutas_validas("Sin nada que citar.")
    assert not ok


def test_comando_a_archivo_inexistente_falla():
    ok, evidencia = v.comandos_validos("`python no_existe.py`")
    assert not ok
    assert "no_existe.py" in evidencia


def test_secreto_en_el_readme_se_detecta():
    ok, _ = v.sin_secretos("GEMINI_API_KEY=abcdefgh1234")
    assert not ok


def test_variable_sin_documentar_se_nombra():
    ok, evidencia = v.variables("## Configuración\n- `ENTORNO` (configuración): x\n")
    assert not ok
    assert "no esta documentada" in evidencia or "documentada" in evidencia


def test_variable_sin_tipo_se_detecta():
    cuerpo = "## Configuración\n" + "".join(f"- `{n}`: x\n" for n in
                                           ("GEMINI_API_KEY", "SERVICIO_SIMULADO", "ENTORNO", "MODELO", "PERMITIR_RESPALDO"))
    ok, evidencia = v.variables(cuerpo)
    assert not ok
    assert "secreto" in evidencia


def test_version_de_python_distinta_se_detecta():
    ok, evidencia = v.version_de_python("Requiere Python 2.7")
    assert not ok
    assert "2.7" in evidencia


def test_puerto_distinto_se_detecta():
    ok, evidencia = v.puertos("Abre http://127.0.0.1:9090")
    assert not ok


def test_diario_cuenta_secciones_y_pide_las_del_readme():
    assert c.falta_en("# P\n\n## Requisitos\nx\n", "Instalación")
    assert not c.falta_en("# P\n\n## Instalación para desarrollo\nx\n", "Instalación")
    assert c.falta_en("# P\nuna linea\n", "Descripción")
