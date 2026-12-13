"""Traducción completa de un documento, página por página, con Claude."""

from langchain_core.messages import HumanMessage

from configuracion.resumen import PAGINAS_EN_PARALELO, TOKENS_TRADUCCION_PAGINA
from nucleo.ia.modelos import crear_modelo
from nucleo.resumen.instrucciones import instrucciones_traduccion
from nucleo.resumen.texto import leer_paginas


def crear_mensaje_pagina(numero, texto, idioma, indicaciones):
    """Arma el mensaje que pide traducir una página.

    Args:
        numero: Número de la página en el original.
        texto: Texto de la página.
        idioma: Nombre del idioma de destino.
        indicaciones: Indicaciones extra del usuario.

    Returns:
        list[HumanMessage]: Mensajes para el modelo.
    """
    instrucciones = instrucciones_traduccion(numero, idioma, indicaciones)
    return [HumanMessage(f"{instrucciones}\n\n<pagina>\n{texto}\n</pagina>")]


def dividir_en_grupos(elementos, tamano):
    """Divide una lista en grupos consecutivos de un tamaño máximo.

    Args:
        elementos: Lista de partida.
        tamano: Elementos por grupo.

    Returns:
        list[list]: Grupos en orden.
    """
    grupos = []
    for inicio in range(0, len(elementos), tamano):
        grupos.append(elementos[inicio:inicio + tamano])
    return grupos


def traducir_documento(
    nombre_modelo, ruta, idioma, al_avanzar=None, indicaciones="", pagina_inicial=None, pagina_final=None
):
    """Traduce un PDF completo, conservando la división por páginas del original.

    Las páginas se traducen en grupos de PAGINAS_EN_PARALELO llamadas simultáneas;
    el resultado mantiene el orden y marca cada página con un título.

    Args:
        nombre_modelo: Identificador del modelo de Claude.
        ruta: Path del PDF.
        idioma: Nombre del idioma de destino, por ejemplo "Inglés".
        al_avanzar: Función opcional que recibe (hechos, total) para mostrar progreso.
        indicaciones: Indicaciones extra del usuario (por ejemplo, terminología).
        pagina_inicial: Primera página del original que se traduce, o None.
        pagina_final: Última página del original que se traduce, o None.

    Returns:
        str: Traducción en Markdown; vacía si el rango no tiene texto digital.

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    paginas = leer_paginas(ruta, pagina_inicial, pagina_final)
    modelo = crear_modelo(nombre_modelo, TOKENS_TRADUCCION_PAGINA)
    partes = []
    hechas = 0
    for grupo in dividir_en_grupos(paginas, PAGINAS_EN_PARALELO):
        mensajes = []
        for numero, texto in grupo:
            mensajes.append(crear_mensaje_pagina(numero, texto, idioma, indicaciones))
        respuestas = modelo.batch(mensajes, config={"max_concurrency": PAGINAS_EN_PARALELO})
        for (numero, _texto), respuesta in zip(grupo, respuestas, strict=True):
            partes.append(f"## Página {numero}\n\n{respuesta.text.strip()}")
        hechas = hechas + len(grupo)
        if al_avanzar:
            al_avanzar(hechas, len(paginas))
    return "\n\n".join(partes)
