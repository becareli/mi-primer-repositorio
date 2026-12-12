"""Introduce UN defecto en una COPIA del proyecto y comprueba que la prueba indicada lo detecta.

Idea de obra: es el ensayo de "la alarma suena?". Se provoca una falla controlada (en una copia,
nunca en tu codigo) y se verifica que el detector la ve. Una prueba que no se entera de un
defecto real no protege nada.

Uso (desde la raiz del repositorio, con el entorno activado):
    python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA

Salida: DETECTADO (codigo 0) | NO DETECTADO (codigo 1) | ERROR (codigo 2).
"""
import os
import shutil
import subprocess
import sys
import tempfile

IGNORAR = shutil.ignore_patterns("__pycache__", ".pytest_cache", ".git", ".venv", "venv", "vectorstore", "vectorstore_simulado", "logs")


def pytest_en(carpeta, prueba):
    entorno = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", SERVICIO_SIMULADO="1")
    return subprocess.run([sys.executable, "-m", "pytest", prueba, "-q", "-x", "-p", "no:cacheprovider"],
                          cwd=carpeta, env=entorno, capture_output=True, text=True)


def error(mensaje):
    print(f"ERROR: {mensaje}")
    sys.exit(2)


def main():
    if len(sys.argv) != 5:
        error('uso: python verificar_defectos.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO" PRUEBA')
    archivo, actual, nuevo, prueba = sys.argv[1:]
    if not os.path.isfile(archivo):
        error(f"no existe el archivo {archivo} (ejecuta desde la raiz del repositorio)")
    if not os.path.isfile(prueba):
        error(f"no existe la prueba {prueba}")
    contenido = open(archivo, encoding="utf-8").read()
    veces = contenido.count(actual)
    if veces != 1:
        error(f'el texto actual debe aparecer exactamente 1 vez en {archivo} y aparece {veces}')

    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as temporal:
        copia = os.path.join(temporal, "copia")
        shutil.copytree(".", copia, ignore=IGNORAR)
        base = pytest_en(copia, prueba)
        if base.returncode != 0:
            error("la prueba ya falla SIN el defecto; arreglala primero (un detector roto no sirve)")
        destino = os.path.join(copia, archivo)
        with open(destino, "w", encoding="utf-8") as f:
            f.write(contenido.replace(actual, nuevo))
        con_defecto = pytest_en(copia, prueba)

    if con_defecto.returncode == 1:
        fallo = next((l for l in con_defecto.stdout.splitlines() if l.startswith("FAILED")), "una prueba fallo")
        print(f"DETECTADO: {fallo}")
        sys.exit(0)
    if con_defecto.returncode == 0:
        print("NO DETECTADO: con el defecto puesto, todas las pruebas siguen pasando.")
        sys.exit(1)
    error(f"pytest termino con codigo {con_defecto.returncode} (no es un fallo de prueba): revisa la copia")


if __name__ == "__main__":
    main()
