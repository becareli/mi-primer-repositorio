"""DIAGNOSTICO de la cadena, eslabon por eslabon (Bloque 39).

Idea de obra: cuando algo falla, no se tira abajo el muro: se abre una ventana de inspeccion
en cada tramo. Este script corre la consulta UN PASO A LA VEZ, en modo simulado (sin clave, sin
costo), e imprime la FORMA de lo que sale de cada tramo (tipos y tamanos), nunca el contenido.
El primer tramo que falla o que sale con una forma rara es el sospechoso.

Uso (desde la raiz del repositorio, con el entorno activado):
    python diagnostico.py
    python diagnostico.py "¿Un edificio de oficinas de 1500 m2 requiere informe favorable?"
"""
import os
import sys
import tempfile

os.environ.setdefault("SERVICIO_SIMULADO", "1")

from servicio import cadena, config  # noqa: E402  (despues de fijar el modo simulado)
from servicio.contratos import ContratoIncumplido  # noqa: E402

PREGUNTA = "¿Un edificio de oficinas de 1500 m2 requiere informe favorable?"


def forma(valor):
    """Describe un valor sin mostrarlo: tipo, largo, claves."""
    if isinstance(valor, dict):
        return f"dict con claves {sorted(valor)}"
    if isinstance(valor, (list, tuple)):
        tipos = sorted({type(v).__name__ for v in valor})
        return f"{type(valor).__name__} de {len(valor)} elemento(s) {tipos}"
    if isinstance(valor, str):
        return f"str de {len(valor)} caracteres"
    return type(valor).__name__


def paso(numero, nombre, funcion):
    try:
        resultado = funcion()
    except ContratoIncumplido as e:
        print(f"  {numero}. {nombre}: CONTRATO ROTO -> {e}")
        sys.exit(1)
    except Exception as e:  # cualquier otra falla: se muestra el TIPO, no el contenido
        print(f"  {numero}. {nombre}: FALLO -> {type(e).__name__}")
        sys.exit(1)
    print(f"  {numero}. {nombre}: OK -> {forma(resultado)}")
    return resultado


def main():
    pregunta = sys.argv[1] if len(sys.argv) > 1 else PREGUNTA
    print("Diagnostico de la cadena (modo simulado, sin red):")
    print(f"  0. configuracion: modelo = {config.estado_modelo()}, entorno = {config.entorno()}")
    rag = cadena.rag
    embeddings, modelo, _ = rag.crear_componentes(True)
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as carpeta:  # indice descartable: no ensucia el repositorio
        almacen, _ = paso(1, "indice", lambda: rag.cargar_indice(embeddings, carpeta))
        limpios, descartados = paso(2, "recuperar", lambda: cadena.recuperar(pregunta, almacen))
        mensajes, citas = paso(3, "construir_prompt", lambda: cadena.construir_prompt(limpios, pregunta))
        texto, uso = paso(4, "generar", lambda: cadena.generar(mensajes, modelo))
        paso(5, "empaquetar", lambda: cadena.empaquetar(texto, citas, uso))
    print("Los 5 tramos cumplen su contrato.")


if __name__ == "__main__":
    main()
