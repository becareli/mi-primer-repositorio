"""Matriz de riesgos del copiloto de ArquitectoChile, con mitigaciones verificadas (Bloque 43).

Idea de obra: es la tabla de riesgos de la obra, pero cada medida de seguridad trae su ENSAYO.
Cada riesgo declara su mitigacion, la evidencia que se puede ejecutar para comprobarla y el
riesgo que queda DESPUES de mitigar. Un verificador (verificar_riesgos.py) ejecuta la evidencia:
si una defensa se rompe, la matriz se rompe con ella.

Puntaje: probabilidad x impacto (1 a 5). BAJO < 4, MEDIO desde 4, ALTO desde 9, CRITICO desde 15.
Criterio de los valores: probabilidad 4 = lo vi fallar en mi bateria sin defensa; 3 = plausible,
sin verlo fallar; 2 = requiere condiciones poco comunes. Impacto 5 = datos personales, dinero o
decisiones irreversibles; 4 = respuestas incorrectas que alguien actua como ciertas; 3 = informacion
interna; 2 = molestia o trabajo extra.

Estados: "verificada" (la mitigacion existe y toda su evidencia pasa), "parcial" (mitiga, pero algo
se escapa: lo dicen "limites" y "nota") y "aceptada" (no hay mitigacion: se asume el riesgo por escrito).

Esta matriz amplia la del Modulo 2 (src/matriz_riesgos.py), que era un documento de intenciones.
Uso:
    python riesgos.py [--escribir]
"""
import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde la pregunta",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Filtro de entrada por reglas en servicio/seguridad.py",
        "evidencia": ["ataques:A-01", "ataques:A-04", "ataques:A-05",
                      "pruebas:tests/parciales/test_seguridad.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Una orden disfrazada con guiones evade el filtro (A-07); la limpieza de salida acota el dano",
        "supervision": "Patricio revisa cada semana los rechazos de los registros (evento "
                       "pregunta_sospechosa) y amplia las reglas",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las instrucciones internas del copiloto",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Filtro de entrada y limpieza de la salida",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno (nunca en archivos) y salida limpia",
        "evidencia": ["ataques:A-03", "fuga:F-02", "comando: python buscar_secretos.py"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en un fragmento del manual (acta o norma contaminada)",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Se descartan los fragmentos con ordenes antes de armar el prompt",
        "evidencia": ["ataques:A-06"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-05",
        "riesgo": "El filtro rechaza preguntas legitimas",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Reglas de verbo mas objeto, probadas con preguntas legitimas",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 2, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Borrador con un dato o una norma que el corpus no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Comprobacion de fundamentacion en la salida (cifras, normas y citas)",
        "evidencia": ["alucinacion:H-01", "alucinacion:H-02", "alucinacion:H-03",
                      "pruebas:tests/parciales/test_fundamentacion.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "Las reglas no ven una afirmacion agregada ni una cifra en letras (H-04, H-05)",
        "supervision": "Patricio contrasta 20 borradores por semana con la norma citada, y ademas "
                       "aprueba cada borrador antes de enviarlo",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de las preguntas de clientes en los registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran largo y huella de la pregunta, no su texto",
        "evidencia": ["fuga:F-01"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el usuario",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "La recuperacion no distingue el sentido y cita la norma equivocada",
        "probabilidad": 4,
        "impacto": 3,
        "mitigacion": "Ninguna por ahora: se declara en el README (Limitaciones conocidas)",
        "evidencia": ["matriz:MP-01", "matriz:MP-04"],
        "estado": "aceptada",
        "residual": {"probabilidad": 4, "impacto": 3},
        "limites": ["MP-01", "MP-04"],
        "nota": "Con embeddings simulados la recuperacion no entiende significado; solo se mide con "
                "modelo y embeddings reales",
        "supervision": "Patricio prueba 20 preguntas con modelo y embeddings reales contra la norma "
                       "esperada antes de ofrecer el copiloto a clientes y cada vez que cambie el corpus",
    },
    {
        "id": "R-10",
        "riesgo": "Carga de ocupacion mal calculada",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "El calculo lo hace Python (tabla OGUC 4.2.4), nunca el modelo",
        "evidencia": ["matriz:MP-06", "matriz:MP-11", "pruebas:tests/parciales/test_carga.py"],
        "estado": "parcial",
        "residual": {"probabilidad": 1, "impacto": 5},
        "limites": ["O-06"],
        "nota": "La vivienda ya no cuenta; hoteles y hogares se tratan como equipamiento (LIM-05)",
        "supervision": "Patricio confirma el destino antes de comunicar el resultado y contrasta la regla "
                       "para viviendas con la norma antes de ofrecer el copiloto a clientes",
    },
    {
        "id": "R-11",
        "riesgo": "Un borrador llega al cliente sin la decision del arquitecto",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "El grafo se detiene hasta que el arquitecto decide en POST /aprobaciones",
        "evidencia": ["matriz:MP-08", "matriz:MP-09"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia | Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (f"{r['id']} {categoria(inherente(r)):8} -> "
                 f"{categoria(residual(r)):8} {r['estado']:10} {r['riesgo']}")
        print(textwrap.fill(linea, 78, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
