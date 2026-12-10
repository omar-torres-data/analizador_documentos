"""Creación del agente con LangChain."""

from langchain.agents import create_agent

from nucleo.preguntas.herramientas import crear_herramienta
from nucleo.preguntas.prompts import construir_prompt


def crear_agente(modelo, bases, asistente, documentos, checkpointer, umbral):
    """Crea el agente que decide cuándo buscar en los documentos.

    Args:
        modelo: ChatAnthropic elegido en la configuración.
        bases: Bases vectoriales (Chroma) de los documentos elegidos.
        asistente: Asistente virtual adaptado a los documentos.
        documentos: Perfiles de los documentos elegidos.
        checkpointer: Memoria de la conversación (InMemorySaver).
        umbral: Similitud mínima del modo de vectorización en uso.

    Returns:
        CompiledStateGraph: Agente listo para invocar con un thread_id.
    """
    herramienta = crear_herramienta(bases, documentos, umbral)
    return create_agent(
        modelo,
        tools=[herramienta],
        system_prompt=construir_prompt(asistente, documentos),
        checkpointer=checkpointer,
    )
