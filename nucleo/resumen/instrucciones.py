"""Instrucciones para el modelo al resumir, traducir e interpretar pedidos."""

from configuracion.resumen import IDIOMAS_RESUMEN, PAGINAS_MAXIMAS, PAGINAS_MINIMAS, PALABRAS_POR_PAGINA


def agregar_indicaciones(instrucciones, indicaciones):
    """Añade al final las indicaciones extra del usuario, si las hay.

    Args:
        instrucciones: Instrucciones base.
        indicaciones: Texto libre del usuario, o cadena vacía.

    Returns:
        str: Instrucciones completas.
    """
    if not indicaciones:
        return instrucciones
    return (
        f"{instrucciones}\nIndicaciones del usuario (síguelas mientras no contradigan las reglas "
        f"anteriores):\n<indicaciones>\n{indicaciones}\n</indicaciones>\n"
    )


def instrucciones_resumen_final(nombre_documento, idioma, paginas, indicaciones=""):
    """Instrucciones para escribir el resumen final.

    Args:
        nombre_documento: Nombre del archivo.
        idioma: Nombre del idioma, por ejemplo "Inglés".
        paginas: Páginas que debe ocupar el resumen.
        indicaciones: Indicaciones extra del usuario (por ejemplo, un enfoque).

    Returns:
        str: Instrucciones para el modelo.
    """
    palabras = paginas * PALABRAS_POR_PAGINA
    minimo = int(palabras * 0.8)
    base = (
        f"Escribe un resumen del documento «{nombre_documento}».\n\n"
        "Reglas:\n"
        f"1. Escribe TODO el resumen en {idioma}, aunque el documento esté en otro idioma.\n"
        f"2. Extensión: entre {minimo} y {palabras} palabras ({paginas} página(s)). "
        "No superes el máximo.\n"
        "3. Usa solo la información del documento. No inventes datos.\n"
        "4. Formato Markdown: secciones con ## (sin título principal), párrafos claros y "
        "viñetas cuando ayuden.\n"
        "5. Incluye: idea central, puntos clave y conclusiones.\n"
        "6. Entrega solo el resumen, sin comentarios antes ni después.\n"
    )
    return agregar_indicaciones(base, indicaciones)


def instrucciones_resumen_parcial(numero, total):
    """Instrucciones para resumir un bloque de un documento largo.

    Args:
        numero: Número del bloque (desde 1).
        total: Cantidad de bloques.

    Returns:
        str: Instrucciones para el modelo.
    """
    return (
        f"Este es el bloque {numero} de {total} de un documento largo. Toma notas detalladas "
        "de sus ideas, datos y conclusiones, indicando las páginas. Solo las notas."
    )


def instrucciones_traduccion(numero_pagina, idioma, indicaciones=""):
    """Instrucciones para traducir una página completa.

    Args:
        numero_pagina: Número de la página en el original.
        idioma: Nombre del idioma de destino.
        indicaciones: Indicaciones extra del usuario (por ejemplo, terminología).

    Returns:
        str: Instrucciones para el modelo.
    """
    base = (
        f"Traduce al {idioma} el texto completo de la página {numero_pagina} de un documento.\n\n"
        "Reglas:\n"
        "1. Traduce TODO el texto: no resumas, no omitas ni agregues contenido.\n"
        "2. Conserva el orden, los títulos, los párrafos, las listas, los números, las fórmulas "
        "y las referencias bibliográficas.\n"
        "3. Usa la terminología técnica correcta del área.\n"
        "4. Formato Markdown simple: ### para títulos, viñetas para listas. Une las líneas "
        "que el PDF cortó a mitad de frase.\n"
        f"5. Si un fragmento ya está en {idioma}, déjalo igual.\n"
        "6. Entrega solo la traducción, sin comentarios antes ni después.\n"
    )
    return agregar_indicaciones(base, indicaciones)


def describir_idiomas():
    """Lista los idiomas disponibles con su código, para el intérprete de pedidos.

    Returns:
        str: Por ejemplo "es = Español, en = Inglés".
    """
    partes = []
    for codigo, nombre in IDIOMAS_RESUMEN.items():
        partes.append(f"{codigo} = {nombre}")
    return ", ".join(partes)


def instrucciones_interpretar_pedido(nombre_documento, paginas_documento):
    """Instrucciones para convertir un pedido escrito en opciones de la pestaña.

    Args:
        nombre_documento: Nombre del PDF elegido.
        paginas_documento: Páginas del PDF.

    Returns:
        str: Instrucciones para el modelo.
    """
    return (
        "Eres el asistente de la pestaña «Resumen y traducción». El usuario eligió el documento "
        f"«{nombre_documento}» ({paginas_documento} páginas) y escribió lo que quiere hacer con él.\n"
        "Convierte su pedido en opciones:\n"
        "- tarea: «resumen» o «traduccion» (traducción completa, sin resumir).\n"
        f"- idioma: uno de estos códigos: {describir_idiomas()}.\n"
        f"- paginas_resumen: extensión del resumen, de {PAGINAS_MINIMAS} a {PAGINAS_MAXIMAS} páginas.\n"
        "- formato: «pdf» o «word».\n"
        "- pagina_inicial y pagina_final: solo si pide una parte del documento por páginas.\n"
        "- indicaciones: lo demás que pida (enfoque, estilo, público, terminología), en una frase.\n"
        "Deja en null lo que el usuario no mencione. Si el pedido no es un resumen ni una "
        "traducción del documento (por ejemplo, una pregunta sobre su contenido o un idioma no "
        "disponible), marca es_posible como false y explica en mensaje, en español y en una frase, "
        "qué puede pedir. Para responder preguntas sobre el documento está la pestaña Preguntas."
    )
