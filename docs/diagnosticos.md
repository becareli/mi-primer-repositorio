# Diagnósticos de fallas de la cadena

Una nota por falla, con cinco campos. Sirve para que la misma falla no se investigue dos veces.
Estas dos fallas se **provocaron a propósito** en ensayo (no ocurrieron en un cliente real) para
comprobar que el método de diagnóstico y las guardias funcionan.

## D-1 · El modelo entrega los tokens como texto

- **Síntoma:** `POST /consultas` responde 500 `error_interno`; el cliente solo ve "Ocurrio un error inesperado."
- **Dónde se rompió:** entre `generar` y `empaquetar` (el contrato de `uso`). Se ubicó con `python diagnostico.py`: el paso 4 mostró `CONTRATO ROTO`.
- **Causa:** `generar` devolvió `input_tokens` como texto ("ciento ochenta") y el contrato exige un entero.
- **Arreglo:** corregir al **productor** (`generar`), porque el contrato escrito dice que los tokens son enteros; el consumidor (`empaquetar`) no se toca.
- **Qué lo evita:** la guardia `exigir(Uso, uso, "generar")` en `servicio/cadena.py` y la prueba `tests/parciales/test_generar.py::test_contrato_devuelve_texto_y_uso_con_su_forma`.

## D-2 · Un documento recuperado sin fuente

- **Síntoma:** la respuesta saldría con una cita `[1]` que apunta a "desconocida" (una norma que nadie puede verificar).
- **Dónde se rompió:** entre `recuperar` y `construir_prompt` (el contrato de `Fragmento`). `diagnostico.py` lo marcaría en el paso 2.
- **Causa:** un trozo del índice sin el campo `fuente` en su metadata (indice viejo, sin reindexar).
- **Arreglo:** reindexar con `python src\indexar_corpus.py --reindexar`; el productor era el índice, no el prompt.
- **Qué lo evita:** la guardia `exigir(list[Fragmento], ...)` en `recuperar`, que corta con el mensaje "el componente 'recuperar' rompio su contrato en: 0.fuente" (sin copiar el texto del documento), y `tests/parciales/test_contratos.py`.
