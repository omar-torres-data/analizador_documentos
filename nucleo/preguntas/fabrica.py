"""Creación del agente con LangChain."""

from langchain.agents import create_agent

from nucleo.preguntas.herramientas import crear_herramienta
from nucleo.preguntas.prompts import construir_prompt


def crear_agente(modelo, recuperador, asistente, documentos, checkpointer):
    """Crea el agente que decide cuándo buscar en los documentos.

    Args:
        modelo: ChatAnthropic elegido en la configuración.
        recuperador: Estrategia de recuperación (implementación de Recuperador).
        asistente: Asistente virtual adaptado a los documentos.
        documentos: Perfiles de los documentos elegidos.
        checkpointer: Memoria de la conversación (InMemorySaver).

    Returns:
        CompiledStateGraph: Agente listo para invocar con un thread_id.
    """
    herramienta = crear_herramienta(recuperador, documentos)
    return create_agent(
        modelo,
        tools=[herramienta],
        system_prompt=construir_prompt(asistente, documentos),
        checkpointer=checkpointer,
    )
