"""Caso de uso: crear una cuenta y confirmar el correo."""

from configuracion.seguridad import EXIGIR_VERIFICACION_CORREO
from nucleo.usuarios.codigos import comprobar_codigo, emitir_codigo
from nucleo.usuarios.contrasenas import cifrar_contrasena
from nucleo.usuarios.entidades import PROPOSITO_VERIFICACION, ErrorCuenta
from nucleo.usuarios.validaciones import (
    normalizar,
    validar_contrasena,
    validar_correo,
    validar_nombre_usuario,
)


def registrar_usuario(repositorio, enviador, nombre_usuario, correo, contrasena, confirmacion):
    """Crea una cuenta nueva y, si se exige, envía el código para confirmar el correo.

    Args:
        repositorio: RepositorioUsuarios.
        enviador: EnviadorCorreo, o None si no se exige confirmar el correo.
        nombre_usuario: Nombre elegido.
        correo: Correo electrónico.
        contrasena: Contraseña elegida.
        confirmacion: La contraseña escrita otra vez.

    Returns:
        Cuenta: La cuenta creada (sin verificar si se exige confirmar el correo).

    Raises:
        ErrorCuenta: Si algún dato no es válido o ya está en uso.
    """
    nombre_usuario = normalizar(nombre_usuario)
    correo = normalizar(correo)
    validar_nombre_usuario(nombre_usuario)
    validar_correo(correo)
    validar_contrasena(contrasena, confirmacion)
    if repositorio.existe_nombre(nombre_usuario):
        raise ErrorCuenta("Ese nombre de usuario ya existe. Elige otro.")
    if repositorio.existe_correo(correo):
        raise ErrorCuenta("Ese correo ya tiene una cuenta. Inicia sesión o recupera tu contraseña.")

    cuenta = repositorio.crear_cuenta(
        nombre_usuario, correo, cifrar_contrasena(contrasena), not EXIGIR_VERIFICACION_CORREO
    )
    if EXIGIR_VERIFICACION_CORREO and enviador is not None:
        emitir_codigo(repositorio, enviador, cuenta, PROPOSITO_VERIFICACION)
    return cuenta


def verificar_correo(repositorio, id_usuario, codigo):
    """Confirma el correo de una cuenta con el código recibido.

    Args:
        repositorio: RepositorioUsuarios.
        id_usuario: Cuenta a confirmar.
        codigo: Código escrito por el usuario.

    Returns:
        Usuario: Datos públicos de la cuenta ya confirmada.

    Raises:
        ErrorCuenta: Si el código no es válido.
    """
    comprobar_codigo(repositorio, id_usuario, PROPOSITO_VERIFICACION, codigo)
    repositorio.marcar_verificado(id_usuario)
    cuenta = repositorio.buscar_por_id(id_usuario)
    if cuenta is None:
        raise ErrorCuenta("La cuenta ya no existe.")
    return cuenta.a_usuario()


def reenviar_verificacion(repositorio, enviador, id_usuario):
    """Envía un código de confirmación nuevo (el anterior deja de servir).

    Args:
        repositorio: RepositorioUsuarios.
        enviador: EnviadorCorreo.
        id_usuario: Cuenta pendiente de confirmar.

    Raises:
        ErrorCuenta: Si la cuenta no existe o no se pudo enviar el correo.
    """
    cuenta = repositorio.buscar_por_id(id_usuario)
    if cuenta is None:
        raise ErrorCuenta("La cuenta ya no existe.")
    emitir_codigo(repositorio, enviador, cuenta, PROPOSITO_VERIFICACION)
