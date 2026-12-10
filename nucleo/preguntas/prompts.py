"""Construcción del prompt del sistema: instrucciones del rol + reglas fijas de RAG."""

REGLAS_RAG = """Reglas para usar los documentos (no cambian con el rol):
1. Usa la herramienta buscar_documentos para cualquier pregunta sobre el contenido de los documentos disponibles.
2. Si la pregunta es ajena a los temas de los documentos, no busques: responde que esa información no está en los documentos cargados.
3. Para saludos o mensajes que no son preguntas, responde con brevedad y sin buscar.
4. Responde solo con lo que encuentres en los documentos y cita la fuente y la página de cada dato con el formato (archivo, p. N).
5. Si la búsqueda no devuelve fragmentos relevantes o no contienen la respuesta, dilo con claridad; no inventes.
6. Responde en español y usa Markdown sencillo (párrafos, listas y negritas) cuando ayude a la lectura."""


def describir_documentos(documentos):
    """Describe los documentos elegidos para que el agente sepa qué contienen.

    Args:
        documentos: Perfiles de los documentos (fuente, temas, resumen).

    Returns:
        str: Una línea por documento con su resumen y sus temas.
    """
    lineas = []
    for documento in documentos:
        resumen = documento.get("resumen", "")
        lineas.append(
            f"- {documento['fuente']}: {resumen} Temas: {documento.get('temas', '')}."
        )
    return "\n".join(lineas)


def construir_prompt(asistente, documentos):
    """Arma el prompt del sistema del agente.

    Args:
        asistente: Asistente virtual adaptado a la especialidad de los documentos
            (diccionario con nombre, especialidad e instrucciones).
        documentos: Perfiles de los documentos elegidos.

    Returns:
        str: Prompt con tres partes: asistente, documentos disponibles y reglas de RAG.
    """
    return (
        f"# Rol: {asistente['nombre']} (especialidad: {asistente['especialidad']})\n"
        f"{asistente['instrucciones']}\n\n"
        f"# Documentos disponibles\n"
        f"{describir_documentos(documentos)}\n\n"
        f"# {REGLAS_RAG}"
    )
