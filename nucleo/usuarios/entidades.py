"""Datos de las cuentas y error común de las operaciones."""

from dataclasses import dataclass

PROPOSITO_VERIFICACION = "verificacion"
PROPOSITO_RECUPERACION = "recuperacion"


class ErrorCuenta(Exception):
    """Error que se puede mostrar tal cual al usuario."""


class CuentaSinVerificar(ErrorCuenta):
    """La contraseña es correcta, pero falta confirmar el correo.

    Attributes:
        id_usuario: Cuenta que debe verificarse.
    """

    def __init__(self, id_usuario):
        """Crea el error con la cuenta pendiente de verificación.

        Args:
            id_usuario: Identificador de la cuenta.
        """
        super().__init__("Confirma tu correo con el código que te enviamos.")
        self.id_usuario = id_usuario


@dataclass(frozen=True)
class Usuario:
    """Datos públicos de un usuario (se guardan en la sesión)."""

    id: int
    nombre_usuario: str
    correo: str


@dataclass(frozen=True)
class Cuenta:
    """Cuenta completa tal como está guardada (incluye datos de seguridad)."""

    id: int
    nombre_usuario: str
    correo: str
    hash_contrasena: str
    verificado: bool
    intentos_fallidos: int
    bloqueado_hasta: str | None

    def a_usuario(self):
        """Devuelve solo los datos públicos.

        Returns:
            Usuario: Datos sin información de seguridad.
        """
        return Usuario(self.id, self.nombre_usuario, self.correo)


@dataclass(frozen=True)
class CodigoGuardado:
    """Código de un solo uso tal como está guardado."""

    id: int
    hash_codigo: str
    vence: str
    intentos: int
