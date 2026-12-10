"""Caso de uso: restablecer la contraseña olvidada con un código enviado al correo."""

from nucleo.usuarios.codigos import comprobar_codigo, emitir_codigo
from nucleo.usuarios.contrasenas import cifrar_contrasena
from nucleo.usuarios.entidades import PROPOSITO_RECUPERACION, ErrorCuenta
from nucleo.usuarios.validaciones import normalizar, validar_contrasena


def solicitar_recuperacion(repositorio, enviador, correo):
    """Envía un código de recuperación si el correo tiene cuenta.

    No avisa si el correo no existe, para no revelar qué cuentas existen.

    Args:
        repositorio: RepositorioUsuarios.
        enviador: EnviadorCorreo.
        correo: Correo de la cuenta.

    Raises:
        ErrorCuenta: Si no se pudo enviar el correo.
    """
    cuenta = repositorio.buscar_por_nombre_o_correo(normalizar(correo))
    if cuenta is None or cuenta.correo != normalizar(correo):
        return
    emitir_codigo(repositorio, enviador, cuenta, PROPOSITO_RECUPERACION)


def restablecer_contrasena(repositorio, correo, codigo, contrasena, confirmacion):
    """Cambia la contraseña olvidada usando el código recibido.

    Como el código llegó al correo, también confirma el correo y quita el bloqueo.

    Args:
        repositorio: RepositorioUsuarios.
        correo: Correo de la cuenta.
        codigo: Código escrito por el usuario.
        contrasena: Contraseña nueva.
        confirmacion: La contraseña nueva escrita otra vez.

    Raises:
        ErrorCuenta: Si el código o la contraseña no son válidos.
    """
    cuenta = repositorio.buscar_por_nombre_o_correo(normalizar(correo))
    if cuenta is None:
        raise ErrorCuenta("El código no es válido o ya venció. Pide uno nuevo.")
    validar_contrasena(contrasena, confirmacion)
    comprobar_codigo(repositorio, cuenta.id, PROPOSITO_RECUPERACION, codigo)
    repositorio.cambiar_contrasena(cuenta.id, cifrar_contrasena(contrasena))
    repositorio.marcar_verificado(cuenta.id)
    repositorio.reiniciar_fallos(cuenta.id)
