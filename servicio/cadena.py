"""LA CADENA EN COMPONENTES (Bloque 39): cada eslabon de la consulta, por separado.

Idea de obra: hasta ahora la consulta era un solo muro colado de una vez (servicio_rag.consultar).
Si algo fallaba, no se sabia en que tramo. Aqui cada tramo es una pieza que se puede
ensayar sola, como probar una viga en el laboratorio antes de ponerla en la estructura.

    recuperar -> construir_prompt -> generar -> empaquetar          (y ejecutar las une)

Cada pieza recibe lo que necesita POR ARGUMENTO (el almacen, el modelo): asi una prueba parcial
puede pasarle un "doble" (un almacen o un modelo de mentira) sin red, sin clave y sin Docker.
"""
import logging
import uuid

import servicio_rag as rag
import indexar_corpus as ic
from servicio import fundamentacion, seguridad
from servicio.contratos import ContratoIncumplido, Fragmento, Uso, exigir, fragmentos_de
from logging_rag import filtrar_documentos_sospechosos, huella
from recuperacion import formatear_contexto
from registro_rag import TARIFA_ENTRADA_POR_MILLON, TARIFA_SALIDA_POR_MILLON, estimar_costo, medir


SIN_RESPALDO = ("No pude verificar la respuesta contra las normas recuperadas. "
                "Derivo la consulta a revision del Arquitecto Revisor Independiente.")


def recuperar(pregunta, almacen, k=rag.K):
    """Eslabon 1: trae los k trozos mas cercanos y descarta los sospechosos de inyeccion.

    Devuelve (limpios, descartados). `almacen` es cualquier objeto con as_retriever()."""
    documentos = almacen.as_retriever(search_kwargs={"k": k}).invoke(pregunta)
    exigir(list, documentos, "almacen")
    limpios, descartados = filtrar_documentos_sospechosos(documentos)
    for d in list(limpios):  # segunda mano de reglas (Bloque 43): las mismas que revisan la pregunta
        regla = seguridad.detectar_inyeccion(d.page_content)
        if regla:
            limpios.remove(d)
            descartados.append((d, [regla]))
            rag.evento("fragmento_descartado", logging.WARNING, fuente=d.metadata.get("fuente"), regla=regla)
    exigir(list[Fragmento], fragmentos_de(limpios), "recuperar")  # guardia: cada trozo trae texto y fuente
    return limpios, descartados


def construir_prompt(documentos, pregunta):
    """Eslabon 2: arma los mensajes para el modelo y el mapa numero -> fuente.

    Devuelve (mensajes, citas). Los documentos van dentro de <contexto>, como DATO."""
    contexto, citas = formatear_contexto(documentos)
    return rag.construir_mensajes(contexto, pregunta), citas


def generar(mensajes, modelo):
    """Eslabon 3: llama al modelo (real o simulado). Devuelve (texto, uso_de_tokens)."""
    mensaje = modelo.invoke(mensajes)
    texto = rag.texto_de(mensaje.content).strip()
    uso = dict(getattr(mensaje, "usage_metadata", None) or {})
    exigir(Uso, uso, "generar")  # guardia: los tokens son numeros enteros
    return texto, uso


def empaquetar(texto, citas, uso):
    """Eslabon 4: verifica las citas [n] y arma la respuesta final con su lista de Fuentes.

    Sin ninguna cita valida no se distingue de una alucinacion: se deriva (SIN_CITA)."""
    exigir(str, texto, "generar")  # guardia: lo que llega a empaquetar es texto
    exigir(dict[int, str], citas, "construir_prompt")  # guardia: citas numero -> fuente
    usadas = rag.citas_usadas(texto, citas)
    costo = estimar_costo(uso, TARIFA_ENTRADA_POR_MILLON, TARIFA_SALIDA_POR_MILLON)
    if not usadas:
        return {"respuesta": rag.SIN_CITA, "fuentes": [], "costo_usd": costo}
    lista = "\n".join(f"[{n}] {citas[n]}" for n in usadas)
    return {"respuesta": f"{texto}\n\nFuentes:\n{lista}",
            "fuentes": [citas[n] for n in usadas], "costo_usd": costo}


def ejecutar(pregunta, simulado=False, directorio=None, k=rag.K, almacen=None, modelo=None):
    """Une los 4 eslabones. Misma forma de salida que servicio_rag.consultar.

    `almacen` y `modelo` se pueden inyectar (pruebas de cadena); si faltan, se crean como siempre."""
    token = rag.trace_id_var.set("trace-" + uuid.uuid4().hex[:8])
    resultado = {"trace_id": rag.trace_id_var.get(), "respuesta": "", "fuentes": [],
                 "simulado": simulado, "costo_usd": None, "tiempos_ms": {}, "error": None}
    try:
        rag.evento("consulta_recibida", pregunta_len=len(pregunta), pregunta_huella=huella(pregunta),
                   prompt_huella=huella(rag.PROMPT_SISTEMA), simulado=simulado)
        if almacen is None or modelo is None:
            embeddings, modelo_real, dir_defecto = rag.crear_componentes(simulado)
            modelo = modelo or modelo_real
            if almacen is None:
                almacen, estado_indice = rag.cargar_indice(embeddings, directorio or dir_defecto)
                rag.evento("indice", **estado_indice)

        tiempos = {}
        with medir(tiempos, "recuperacion"):
            limpios, descartados = recuperar(pregunta, almacen, k)
        if not limpios:  # el unico contexto estaba contaminado (o no hubo): no se le pide nada al modelo
            rag.evento("sin_contexto_confiable", logging.WARNING, n_descartados=len(descartados))
            resultado["respuesta"] = rag.SIN_CONTEXTO
            return resultado

        mensajes, citas = construir_prompt(limpios, pregunta)
        with medir(tiempos, "generacion"):
            texto, uso = generar(mensajes, modelo)
        exigir(str, texto, "generar")  # guardia antes de limpiar: lo que sale del modelo es texto
        texto = seguridad.limpiar_salida(texto, internos=[rag.PROMPT_SISTEMA])  # 3a reja: la salida
        problemas = fundamentacion.problemas_de_respaldo(
            texto, [d.page_content + " " + d.metadata.get("fuente", "") for d in limpios], SIN_RESPALDO)
        if problemas:  # el borrador dice algo que las normas recuperadas no respaldan: no sale
            rag.evento("respuesta_sin_respaldo", logging.WARNING,
                       codigos=",".join(codigo for codigo, _ in problemas))  # solo codigos, nunca el texto
            empaque = {"respuesta": SIN_RESPALDO, "fuentes": [],
                       "costo_usd": estimar_costo(uso, TARIFA_ENTRADA_POR_MILLON, TARIFA_SALIDA_POR_MILLON)}
        else:
            empaque = empaquetar(texto, citas, uso)
        if not empaque["fuentes"]:
            rag.evento("respuesta_sin_cita", logging.WARNING, respuesta_len=len(texto))
        resultado.update(empaque)
        resultado["tiempos_ms"] = {e: round(s * 1000, 1) for e, s in tiempos.items()}
        rag.evento("consumo_llm", modelo="simulado" if simulado else rag.MODELO_CHAT,
                   input_tokens=uso.get("input_tokens"), output_tokens=uso.get("output_tokens"),
                   costo_usd=resultado["costo_usd"], tiempos_ms=resultado["tiempos_ms"],
                   n_fuentes=len(resultado["fuentes"]), respuesta_len=len(resultado["respuesta"]))
        return resultado
    except ContratoIncumplido:
        rag.evento("contrato_incumplido", logging.ERROR)  # falla nuestra: sube al manejador de errores
        raise
    except Exception as error:  # red, cuota, clave: se registra el TIPO, nunca el contenido
        rag.evento("error_servicio", logging.ERROR, tipo=type(error).__name__)
        resultado["error"] = ic.explicar_error_red(error)
        resultado["respuesta"] = "El servicio no pudo responder ahora: " + resultado["error"]
        return resultado
    finally:
        rag.trace_id_var.reset(token)
