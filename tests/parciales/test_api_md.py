"""Pruebas del generador de la referencia de la API: funciones pequenas, sin levantar nada."""
import generar_api_md as g


def test_curl_de_un_get():
    assert g.curl({"metodo": "GET", "ruta": "/salud"}) == "curl -s http://127.0.0.1:8000/salud"


def test_curl_de_un_post_lleva_cabecera_y_cuerpo():
    ej = {"metodo": "POST", "ruta": "/consultas"}
    orden = g.curl(ej, {"pregunta": "plazo"})
    assert "Content-Type: application/json" in orden
    assert '{"pregunta": "plazo"}' in orden


def test_python_equivalente_no_usa_comillas_dobles_en_el_cuerpo():
    orden = g.python_de({"metodo": "POST", "ruta": "/consultas"}, {"pregunta": "plazo"})
    assert orden.startswith('python -c "import httpx2;')
    assert "json={'pregunta': 'plazo'}" in orden


def test_regla_resume_longitud_formato_y_minimo():
    assert g.regla({"minLength": 3, "maxLength": 1000}) == "3 a 1000 caracteres"
    assert "trace-" in g.regla({"pattern": "^trace-[0-9a-f]{8}$"})
    assert "mayor que 0" in g.regla({"exclusiveMinimum": 0})
    assert g.regla({}) == "sin restricción"


def test_comprobar_detecta_un_documento_viejo(tmp_path, monkeypatch):
    viejo = tmp_path / "api.md"
    viejo.write_text("# otra cosa", encoding="utf-8")
    monkeypatch.setattr(g, "SALIDA", viejo)
    assert g.main(["--comprobar"]) == 1


def test_comprobar_acepta_el_documento_nuevo(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    assert g.main([]) == 0
    assert g.main(["--comprobar"]) == 0


def test_el_folio_real_no_aparece_en_el_documento(tmp_path, monkeypatch):
    nuevo = tmp_path / "api.md"
    monkeypatch.setattr(g, "SALIDA", nuevo)
    g.main([])
    texto = nuevo.read_text(encoding="utf-8")
    assert g.FOLIO in texto
    assert "bandeja_salida/respuesta_" in texto and str(tmp_path) not in texto


def test_todas_las_operaciones_tienen_ejemplos():
    assert g.sin_ejemplos(g.app.openapi()) == []


def test_una_operacion_sin_ejemplos_se_nombra(monkeypatch):
    monkeypatch.setattr(g, "EJEMPLOS", [e for e in g.EJEMPLOS if e["ruta"] != "/precalificaciones"])
    assert "POST /precalificaciones" in g.sin_ejemplos(g.app.openapi())


def test_la_carpeta_temporal_de_windows_tambien_se_oculta():
    carpeta = "C:\\Users\\x\\Temp\\bandeja_salida"
    en_json = '"archivo": "C:\\\\Users\\\\x\\\\Temp\\\\bandeja_salida/respuesta_trace-1a2b3c4d.md"'
    assert g.ocultar_carpeta(en_json, carpeta) == '"archivo": "bandeja_salida/respuesta_trace-1a2b3c4d.md"'
