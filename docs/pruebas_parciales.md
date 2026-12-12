# Plan de pruebas parciales del copiloto de ArquitectoChile

**Idea de obra:** antes de colar la cadena completa, se ensaya cada pieza sola, como se prueba una
viga en el laboratorio antes de ponerla en la estructura. Si una pieza falla, se sabe cual.

**Reglas:** una prueba parcial no usa red, ni clave real, ni contenedores, ni el cliente HTTP, ni el
entorno real del equipo. Cada archivo tiene al menos 3 pruebas y una `test_contrato*` que mira la
**forma** (campos y tipos), nunca los valores.

**Como se llenó la ultima columna:** con `python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA`,
que provoca el defecto en una copia del proyecto y comprueba que la prueba lo ve.

| Componente | Entrada | Salida | Doble | Archivo | Defecto introducido | Detectado |
|---|---|---|---|---|---|---|
| Configuración (`servicio/config.py`) | variables de entorno | estado del modelo, clave | `monkeypatch` con valores falsos | tests/parciales/test_parcial_config.py | `estado_modelo` siempre dice "configurado" aunque falte la clave | sí |
| Calculadora de carga (`src/carga_ocupacion.py`) | destino y m² | personas, ¿uso público? | ninguno (función pura) | tests/parciales/test_carga.py | umbral `>=` en vez de `>`: 100 personas pasarían a uso público | sí |
| Precalificación (`servicio/logica.py`) | lista de sectores | carga total, ¿informe obligatorio? | sectores simples (objetos de mentira) | tests/parciales/test_precalificar.py | `informe_obligatorio` queda siempre en falso | sí |
| Filtro anti-inyección (`src/logging_rag.py`) | texto | lista de patrones sospechosos | ninguno (función pura) | tests/parciales/test_filtro.py | se deja de pasar el texto a minúsculas antes de buscar | sí |
| Recuperar (`servicio/cadena.py`) | pregunta y almacén | (limpios, descartados) | almacén falso de respuesta fija | tests/parciales/test_recuperar.py | no se descartan los documentos sospechosos | sí |
| Construir prompt (`servicio/cadena.py`) | documentos y pregunta | mensajes y mapa de citas | ninguno (función pura) | tests/parciales/test_prompt.py | la pregunta del cliente no viaja al modelo | sí |
| Generar (`servicio/cadena.py`) | mensajes y modelo | texto y tokens | modelo de respuesta fija y modelo espía | tests/parciales/test_generar.py | no se limpian los espacios del texto del modelo | sí |
| Empaquetar (`servicio/cadena.py`) | texto, citas y tokens | respuesta, fuentes, costo | ninguno (función pura) | tests/parciales/test_empaquetar.py | se listan todas las fuentes, no solo las citadas | sí |

## Lo que este plan NO cubre (y quien lo cubre)

- **La guardia de contratos** tiene sus propias pruebas: `tests/parciales/test_contratos.py`.
- **La cadena completa** y la API (consulta, aprobación del arquitecto, errores) las ensaya `tests/test_api.py`
  con la tabla de 19 casos, y `tests/test_contratos_api.py` comprueba que un contrato roto da un 500 limpio.
- **El grafo de aprobación humana** (`decidir`) se prueba solo a traves de la API (necesita el grafo completo).
