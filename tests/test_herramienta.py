"""Pruebas de la herramienta del agente con un recuperador falso."""

from langchain_core.messages import ToolMessage

from nucleo.preguntas.herramientas import SIN_RESULTADOS, crear_herramienta
from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado

DOCUMENTOS = [{"fuente": "apuntes.pdf", "temas": "algoritmos"}]


class RecuperadorFalso:
    """Doble de prueba de Recuperador: devuelve fragmentos fijos."""

    def __init__(self, fragmentos: list[FragmentoRecuperado]) -> None:
        """Guarda los fragmentos que devolverá.

        Args:
            fragmentos: Fragmentos fijos.
        """
        self.fragmentos = fragmentos

    def recuperar(self, pregunta: str) -> list[FragmentoRecuperado]:
        """Devuelve los fragmentos fijos.

        Args:
            pregunta: Consulta (se ignora).

        Returns:
            list[FragmentoRecuperado]: Fragmentos fijos.
        """
        return self.fragmentos


def invocar(fragmentos: list[FragmentoRecuperado]) -> ToolMessage:
    """Ejecuta la herramienta como lo haría el agente.

    Args:
        fragmentos: Fragmentos que devuelve el recuperador falso.

    Returns:
        ToolMessage: Respuesta de la herramienta con su artefacto.
    """
    herramienta = crear_herramienta(RecuperadorFalso(fragmentos), DOCUMENTOS)
    llamada = {"type": "tool_call", "id": "1", "name": "buscar_documentos", "args": {"consulta": "pregunta"}}
    return herramienta.invoke(llamada)


def test_sin_fragmentos_aprobados_devuelve_mensaje_claro() -> None:
    """Sin fragmentos, el agente recibe el aviso de que no hay información y ningún contexto."""
    mensaje = invocar([])
    assert mensaje.content == SIN_RESULTADOS
    assert mensaje.artifact == []


def test_cita_fuente_y_pagina() -> None:
    """El contexto conserva el formato [fuente, página N] y el artefacto lleva la nota."""
    mensaje = invocar([FragmentoRecuperado("BFS recorre por niveles.", "apuntes.pdf", 8, 0.92)])
    assert mensaje.content == "[apuntes.pdf, página 8]\nBFS recorre por niveles."
    assert mensaje.artifact == [{"fuente": "apuntes.pdf", "pagina": 8, "nota": 0.92}]
