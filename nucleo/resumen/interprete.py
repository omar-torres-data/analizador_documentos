"""Convierte un pedido escrito en el chat en las opciones de la pestaña Resumen y traducción."""

from typing import Literal

from langchain_core.messages import HumanMessage, SystemMessage
from pydantic import BaseModel, Field

from configuracion.resumen import (
    IDIOMAS_RESUMEN,
    PAGINAS_MAXIMAS,
    PAGINAS_MINIMAS,
    TAREAS,
    TOKENS_INTERPRETACION,
)
from nucleo.ia.modelos import crear_modelo
from nucleo.resumen.instrucciones import instrucciones_interpretar_pedido


class PedidoDocumento(BaseModel):
    """Opciones que el modelo extrae del pedido del usuario."""

    es_posible: bool = Field(description="True si el pedido es un resumen o una traducción del documento.")
    mensaje: str = Field(default="", description="Si no es posible, qué puede pedir el usuario (en español).")
    tarea: Literal["resumen", "traduccion"] | None = None
    idioma: str | None = Field(default=None, description="Código del idioma de destino.")
    paginas_resumen: int | None = Field(default=None, description="Extensión del resumen en páginas.")
    formato: Literal["pdf", "word"] | None = None
    pagina_inicial: int | None = None
    pagina_final: int | None = None
    indicaciones: str = Field(default="", description="Enfoque, estilo o terminología pedidos.")


def interpretar_pedido(nombre_modelo, pedido, nombre_documento, paginas_documento):
    """Pide al modelo que convierta el texto del usuario en opciones.

    Args:
        nombre_modelo: Identificador del modelo de Claude.
        pedido: Lo que escribió el usuario.
        nombre_documento: Nombre del PDF elegido.
        paginas_documento: Páginas del PDF.

    Returns:
        PedidoDocumento: Opciones entendidas (los campos no mencionados quedan en None).

    Raises:
        anthropic.APIError: Si falla la llamada al modelo.
    """
    modelo = crear_modelo(nombre_modelo, TOKENS_INTERPRETACION).with_structured_output(PedidoDocumento)
    mensajes = [
        SystemMessage(instrucciones_interpretar_pedido(nombre_documento, paginas_documento)),
        HumanMessage(pedido),
    ]
    return modelo.invoke(mensajes)


def limitar(valor, minimo, maximo):
    """Ajusta un número al rango permitido.

    Args:
        valor: Número de partida.
        minimo: Límite inferior.
        maximo: Límite superior.

    Returns:
        int: Valor dentro del rango.
    """
    return max(minimo, min(maximo, valor))


def combinar_opciones(pedido, opciones_actuales, paginas_documento):
    """Completa lo que entendió el modelo con las opciones elegidas en pantalla.

    Lo que el usuario escribió tiene prioridad; lo que no mencionó se toma de
    las selecciones. Los valores fuera de rango se corrigen.

    Args:
        pedido: PedidoDocumento devuelto por interpretar_pedido.
        opciones_actuales: Opciones de las selecciones (tarea, idioma, paginas, formato).
        paginas_documento: Páginas del PDF.

    Returns:
        dict: Opciones completas: tarea, idioma, paginas, formato, indicaciones,
            pagina_inicial y pagina_final.
    """
    opciones = dict(opciones_actuales)
    if pedido.tarea in TAREAS:
        opciones["tarea"] = pedido.tarea
    if pedido.idioma in IDIOMAS_RESUMEN:
        opciones["idioma"] = pedido.idioma
    if pedido.paginas_resumen is not None:
        opciones["paginas"] = limitar(pedido.paginas_resumen, PAGINAS_MINIMAS, PAGINAS_MAXIMAS)
    if pedido.formato is not None:
        opciones["formato"] = pedido.formato
    opciones["indicaciones"] = pedido.indicaciones.strip()
    opciones["pagina_inicial"] = None
    opciones["pagina_final"] = None
    if pedido.pagina_inicial is not None:
        opciones["pagina_inicial"] = limitar(pedido.pagina_inicial, 1, paginas_documento)
    if pedido.pagina_final is not None:
        opciones["pagina_final"] = limitar(pedido.pagina_final, 1, paginas_documento)
    return opciones
