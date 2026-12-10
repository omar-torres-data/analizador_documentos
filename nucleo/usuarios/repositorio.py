"""Interfaz de acceso a los datos de las cuentas.

Los casos de uso dependen de esta interfaz, no de una base de datos concreta.
Para usar otra base (por ejemplo PostgreSQL) se escribe una clase nueva con
estos mismos métodos; el resto del código no cambia.
"""

from typing import Protocol

from nucleo.usuarios.entidades import CodigoGuardado, Cuenta


class RepositorioUsuarios(Protocol):
    """Operaciones de datos que necesitan las cuentas de usuario."""

    def crear_cuenta(self, nombre_usuario: str, correo: str, hash_contrasena: str, verificado: bool) -> Cuenta:
        """Guarda una cuenta nueva y la devuelve con su id."""
        ...

    def buscar_por_id(self, id_usuario: int) -> Cuenta | None:
        """Busca una cuenta por su id."""
        ...

    def buscar_por_nombre_o_correo(self, identificador: str) -> Cuenta | None:
        """Busca una cuenta por nombre de usuario o por correo."""
        ...

    def existe_nombre(self, nombre_usuario: str) -> bool:
        """Indica si el nombre de usuario ya está en uso."""
        ...

    def existe_correo(self, correo: str) -> bool:
        """Indica si el correo ya está registrado."""
        ...

    def marcar_verificado(self, id_usuario: int) -> None:
        """Marca el correo de la cuenta como confirmado."""
        ...

    def cambiar_contrasena(self, id_usuario: int, hash_contrasena: str) -> None:
        """Reemplaza el hash de la contraseña."""
        ...

    def registrar_fallo(self, id_usuario: int, intentos: int, bloqueado_hasta: str | None) -> None:
        """Guarda los intentos fallidos de inicio de sesión y el bloqueo."""
        ...

    def reiniciar_fallos(self, id_usuario: int) -> None:
        """Pone en cero los intentos fallidos y quita el bloqueo."""
        ...

    def guardar_codigo(self, id_usuario: int, proposito: str, hash_codigo: str, vence: str) -> None:
        """Guarda un código nuevo e invalida los anteriores del mismo propósito."""
        ...

    def obtener_codigo(self, id_usuario: int, proposito: str) -> CodigoGuardado | None:
        """Devuelve el último código sin usar de ese propósito."""
        ...

    def sumar_intento_codigo(self, id_codigo: int) -> None:
        """Suma un intento fallido al código."""
        ...

    def marcar_codigo_usado(self, id_codigo: int) -> None:
        """Invalida el código para que no se pueda volver a usar."""
        ...
