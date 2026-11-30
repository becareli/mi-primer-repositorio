r"""Bloque 33: ¿cabe el alcance del MVP en el tiempo que queda?

    python presupuesto\presupuesto_alcance.py
Las horas son estimaciones de Patricio; ajústalas si cambian.
"""
# Tareas con tecnología que nunca usaste cuestan más de lo que parece
FACTOR_NOVEDAD = 1.5
# Horas de laboratorio y trabajo que quedan en el Módulo 3 (estimación: ajústala a tu realidad)
HORAS_DISPONIBLES = 40
# Parte reservada para pruebas, documentación y ensayo de la defensa
RESERVA_PRUEBAS_DOCS = 0.30
# Parte reservada para imprevistos
MARGEN_IMPREVISTOS = 0.20
CAPAS_OBLIGATORIAS = {"api", "rag", "contenedor"}

funcionalidades = [
    {"id": "RF-01", "horas": 3, "capa": "api",
     "nombre": "Endpoint POST /consultas: borrador en JSON con fuentes",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-02", "horas": 1, "capa": "rag",
     "nombre": "Cita obligatoria de la norma con su estado (ya existe en servicio_rag.py)",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-03", "horas": 3, "capa": "otra",
     "nombre": "Precalificacion: carga de ocupacion y uso publico calculados en Python",
     "tipo": "imprescindible", "novedad": False, "sistema_real": False},
    {"id": "RF-04", "horas": 3, "capa": "otra",
     "nombre": "Aprobacion o rechazo del arquitecto por endpoint (interrupt)",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-05", "horas": 3, "capa": "contenedor",
     "nombre": "Contenedor Docker que levanta el servicio con un comando",
     "tipo": "imprescindible", "novedad": True, "sistema_real": False},
    {"id": "RF-06", "horas": 3, "capa": "otra",
     "nombre": "Solicitud de presupuesto con datos simulados del lead",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-07", "horas": 2, "capa": "otra",
     "nombre": "Ficha del cliente extraida de un mensaje libre (funcion ya probada)",
     "tipo": "deseable", "novedad": False, "sistema_real": False},
    {"id": "RF-08", "horas": 20, "capa": "otra",
     "nombre": "Revision automatica de planos y expedientes PDF reales",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-09", "horas": 4, "capa": "otra",
     "nombre": "Envio automatico de correos a clientes reales",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
    {"id": "RF-10", "horas": 8, "capa": "otra",
     "nombre": "Integracion en produccion con el sitio arquitectochile.com",
     "tipo": "deseable", "novedad": True, "sistema_real": True},
]


def horas_reales(f):
    return f["horas"] * (FACTOR_NOVEDAD if f["novedad"] else 1)


def presupuesto():
    neto = 1 - RESERVA_PRUEBAS_DOCS - MARGEN_IMPREVISTOS
    return round(HORAS_DISPONIBLES * neto, 2)


def recortar(lista):
    limite = presupuesto()
    usado = 0.0
    dentro, fuera = [], []
    orden = sorted(lista, key=lambda f: (f["tipo"] != "imprescindible", horas_reales(f)))
    for f in orden:
        h = horas_reales(f)
        if f["sistema_real"]:
            fuera.append((f, "requiere datos o sistemas reales"))
        elif usado + h <= limite:
            dentro.append(f)
            usado += h
        else:
            fuera.append((f, "no cabe en el presupuesto"))
    return dentro, fuera, usado


def informe(lista):
    pedido = sum(horas_reales(f) for f in lista)
    dentro, fuera, usado = recortar(lista)
    print(f"Pedido: {pedido:.1f} h | Presupuesto: {presupuesto():.1f} h "
          f"({pedido / presupuesto():.1f} veces lo disponible)")
    print(f"\nDENTRO DEL MVP ({usado:.1f} h):")
    for f in dentro:
        print(f"  {f['id']} {f['nombre']} [{f['capa']}, {horas_reales(f):.1f} h]")
    print("\nFUERA DE ALCANCE:")
    for f, motivo in fuera:
        print(f"  {f['id']} {f['nombre']} -> {motivo}")
    faltantes = CAPAS_OBLIGATORIAS - {f["capa"] for f in dentro}
    if faltantes:
        print("\nATENCION: capas obligatorias sin cubrir:", ", ".join(sorted(faltantes)))
    else:
        print("\nLas tres capas obligatorias estan cubiertas.")


if __name__ == "__main__":
    informe(funcionalidades)
