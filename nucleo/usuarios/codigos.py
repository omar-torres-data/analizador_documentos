"""Códigos de un solo uso: generarlos, enviarlos por correo y comprobarlos."""

import hashlib
import hmac
import secrets

from configuracion.correo import ASUNTO_RECUPERACION, ASUNTO_VERIFICACION, PLANTILLA_CORREO
from configuracion.seguridad import DIGITOS_CODIGO, MAXIMO_INTENTOS_CODIGO, MINUTOS_VIGENCIA_CODIGO
from nucleo.usuarios.entidades import PROPOSITO_RECUPERACION, PROPOSITO_VERIFICACION, ErrorCuenta
from nucleo.usuarios.tiempo import dentro_de, ya_paso

ASUNTOS = {
    PROPOSITO_VERIFICACION: ASUNTO_VERIFICACION,
    PROPOSITO_RECUPERACION: ASUNTO_RECUPERACION,
}


def generar_codigo():
    """Genera un código numérico aleatorio.

    Returns:
        str: Código de DIGITOS_CODIGO cifras (puede empezar por cero).
    """
    return str(secrets.randbelow(10**DIGITOS_CODIGO)).zfill(DIGITOS_CODIGO)


def cifrar_codigo(codigo):
    """Calcula el hash con el que se guarda un código.

    Args:
        codigo: Código en texto.

    Returns:
        str: Hash SHA-256 en hexadecimal.
    """
    return hashlib.sha256(codigo.strip().encode("utf-8")).hexdigest()


def emitir_codigo(repositorio, enviador, cuenta, proposito):
    """Crea un código nuevo, lo guarda cifrado y lo envía al correo de la cuenta.

    Args:
        repositorio: RepositorioUsuarios.
        enviador: EnviadorCorreo.
        cuenta: Cuenta destinataria.
        proposito: PROPOSITO_VERIFICACION o PROPOSITO_RECUPERACION.

    Raises:
        ErrorCuenta: Si no se pudo enviar el correo.
    """
    codigo = generar_codigo()
    repositorio.guardar_codigo(cuenta.id, proposito, cifrar_codigo(codigo), dentro_de(MINUTOS_VIGENCIA_CODIGO))
    texto = PLANTILLA_CORREO.format(
        usuario=cuenta.nombre_usuario, codigo=codigo, minutos=MINUTOS_VIGENCIA_CODIGO
    )
    enviador.enviar(cuenta.correo, ASUNTOS[proposito], texto)


def comprobar_codigo(repositorio, id_usuario, proposito, codigo):
    """Comprueba un código y, si es correcto, lo invalida.

    Args:
        repositorio: RepositorioUsuarios.
        id_usuario: Cuenta a la que pertenece el código.
        proposito: PROPOSITO_VERIFICACION o PROPOSITO_RECUPERACION.
        codigo: Código escrito por el usuario.

    Raises:
        ErrorCuenta: Si no existe, venció, superó los intentos o no coincide.
    """
    guardado = repositorio.obtener_codigo(id_usuario, proposito)
    if guardado is None or ya_paso(guardado.vence):
        raise ErrorCuenta("El código no es válido o ya venció. Pide uno nuevo.")
    if guardado.intentos >= MAXIMO_INTENTOS_CODIGO:
        raise ErrorCuenta("Demasiados intentos con este código. Pide uno nuevo.")
    if not hmac.compare_digest(guardado.hash_codigo, cifrar_codigo(codigo)):
        repositorio.sumar_intento_codigo(guardado.id)
        raise ErrorCuenta("El código es incorrecto.")
    repositorio.marcar_codigo_usado(guardado.id)
