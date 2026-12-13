"""Genera el resumen de un documento con Claude."""

from langchain_core.messages import HumanMessage

from configuracion.resumen import (
    CARACTERES_POR_BLOQUE,
    MARGEN_TOKENS,
    PALABRAS_POR_PAGINA,
    TOKENS_POR_PALABRA,
    TOKENS_RESUMEN_PARCIAL,
)
from nucleo.ia.modelos import crear_modelo
from nucleo.resumen.instrucciones import instrucciones_resumen_final, instrucciones_resumen_parcial
from nucleo.resumen.texto import dividir_en_bloques, leer_texto_por_paginas


def calcular_max_tokens(paginas):
    """Límite de respuesta suficiente para la extensión pedida.

    Args:
        paginas: Páginas que debe ocupar el resumen.

    Returns:
        int: max_tokens para el modelo.
    """
    return int(paginas * PALABRAS_POR_PAGINA * TOKENS_POR_PALABRA) + MARGEN_TOKENS


def preguntar(modelo, instrucciones, texto):
    """Envía instrucciones y texto al modelo y devuelve su respuesta.

    Args:
        modelo: ChatAnthropic.
        instrucciones: Qué debe hacer el modelo.
        texto: Texto del documento (o notas) a procesar.

    Returns:
        str: Texto de la respuesta.
    """
    mensaje = HumanMessage(f"{instrucciones}\n\n<documento>\n{texto}\n</documento>")
    return modelo.invoke([mensaje]).text.strip()


def condensar_bloques(nombre_modelo, bloques, al_avanzar):
    """Resume cada bloque de un documento largo y une las notas.

    Args:
        nombre_modelo: Identificador del modelo de Claude.
        bloques: Bloques del texto.
        al_avanzar: Función opcional que recibe (hechos, total).

    Returns:
        str: Notas de todos los bloques, en orden.
    """
    modelo = crear_modelo(nombre_modelo, TOKENS_RESUMEN_PARCIAL)
    notas = []
    for indice, bloque in enumerate(bloques):
        notas.append(preguntar(modelo, instrucciones_resumen_parcial(indice + 1, len(bloques)), bloque))
        if al_avanzar:
            al_avanzar(indice + 1, len(bloques) + 1)
    return "\n\n".join(notas)


def resumir_documento(
    nombre_modelo, ruta, idioma, paginas, al_avanzar=None, indicaciones="", pagina_inicial=None, pagina_final=None
):
    """Resume un PDF en el idioma y la extensión pedidos.

    Los documentos que caben en un bloque se resumen en una sola llamada. Los
    más largos se condensan primero por bloques y luego se resumen las notas.

    Args:
        nombre_modelo: Identificador del modelo de Claude.
        ruta: Path del PDF.
        idioma: Nombre del idioma, por ejemplo "Español".
        paginas: Páginas que debe ocupar el resumen.
        al_avanzar: Función opcional que recibe (hechos, total) para mostrar progreso.
        indicaciones: Indicaciones extra del usuario (por ejemplo, un enfoque).
        pagina_inicial: Primera página del original que se resume, o None.
        pagina_final: Última página del original que se resume, o None.

    Returns:
        str: Resumen en Markdown; vacío si el rango no tiene texto digital.

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    texto = leer_texto_por_paginas(ruta, pagina_inicial, pagina_final)
    if not texto:
        return ""
    bloques = dividir_en_bloques(texto, CARACTERES_POR_BLOQUE)
    if len(bloques) > 1:
        texto = condensar_bloques(nombre_modelo, bloques, al_avanzar)
    modelo = crear_modelo(nombre_modelo, calcular_max_tokens(paginas))
    resumen = preguntar(modelo, instrucciones_resumen_final(ruta.name, idioma, paginas, indicaciones), texto)
    if al_avanzar:
        al_avanzar(1, 1)
    return resumen
