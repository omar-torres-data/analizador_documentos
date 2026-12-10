"""Caso de uso: cambiar la contraseña conociendo la actual."""

from nucleo.usuarios.contrasenas import cifrar_contrasena, verificar_contrasena
from nucleo.usuarios.entidades import ErrorCuenta
from nucleo.usuarios.validaciones import validar_contrasena


def cambiar_contrasena(repositorio, id_usuario, actual, nueva, confirmacion):
    """Cambia la contraseña de un usuario que ya inició sesión.

    Args:
        repositorio: RepositorioUsuarios.
        id_usuario: Cuenta del usuario.
        actual: Contraseña actual.
        nueva: Contraseña nueva.
        confirmacion: La contraseña nueva escrita otra vez.

    Raises:
        ErrorCuenta: Si la contraseña actual es incorrecta o la nueva no es válida.
    """
    cuenta = repositorio.buscar_por_id(id_usuario)
    if cuenta is None or not verificar_contrasena(actual, cuenta.hash_contrasena):
        raise ErrorCuenta("La contraseña actual es incorrecta.")
    validar_contrasena(nueva, confirmacion)
    if nueva == actual:
        raise ErrorCuenta("La contraseña nueva debe ser distinta de la actual.")
    repositorio.cambiar_contrasena(id_usuario, cifrar_contrasena(nueva))
