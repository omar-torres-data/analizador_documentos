"""Abstracción de recuperador: lo único que necesita conocer la herramienta del agente."""

from typing import Protocol

from nucleo.preguntas.recuperacion.fragmento import FragmentoRecuperado


class Recuperador(Protocol):
    """Cualquier estrategia que, dada una pregunta, devuelve los fragmentos para el modelo.

    Las implementaciones son intercambiables: el agente no sabe si hay reranker,
    ni qué proveedor se usa.
    """

    def recuperar(self, pregunta: str) -> list[FragmentoRecuperado]:
        """Busca los fragmentos relevantes para una pregunta.

        Args:
            pregunta: Consulta del agente.

        Returns:
            list[FragmentoRecuperado]: Fragmentos del más al menos relevante; vacía si
                ninguno es relevante.
        """
        ...
