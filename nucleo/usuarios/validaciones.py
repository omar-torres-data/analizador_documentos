"""Reglas de nombre de usuario, correo y contraseña."""

import re

from configuracion.seguridad import (
    EXIGIR_LETRA_Y_NUMERO,
    LONGITUD_MAXIMA_USUARIO,
    LONGITUD_MINIMA_CONTRASENA,
    LONGITUD_MINIMA_USUARIO,
    PATRON_USUARIO,
)
from nucleo.usuarios.entidades import ErrorCuenta

PATRON_CORREO = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


def normalizar(texto):
    """Deja un solo espacio entre palabras y pasa a minúsculas.

    Así "Omar  Alberto Torres " y "omar alberto torres" son el mismo usuario.

    Args:
        texto: Texto escrito por el usuario.

    Returns:
        str: Texto normalizado.
    """
    return " ".join(texto.split()).lower()


def validar_nombre_usuario(nombre_usuario):
    """Comprueba que el nombre de usuario cumpla las reglas.

    Args:
        nombre_usuario: Nombre ya normalizado.

    Raises:
        ErrorCuenta: Si no cumple la longitud o tiene caracteres no permitidos.
    """
    if not LONGITUD_MINIMA_USUARIO <= len(nombre_usuario) <= LONGITUD_MAXIMA_USUARIO:
        raise ErrorCuenta(
            f"El usuario debe tener entre {LONGITUD_MINIMA_USUARIO} y "
            f"{LONGITUD_MAXIMA_USUARIO} caracteres."
        )
    if not re.match(PATRON_USUARIO, nombre_usuario):
        raise ErrorCuenta("El usuario solo admite letras, números, espacios, punto, guion y guion bajo.")


def validar_correo(correo):
    """Comprueba que el correo tenga un formato válido.

    Args:
        correo: Correo ya normalizado.

    Raises:
        ErrorCuenta: Si el formato no es válido.
    """
    if not re.match(PATRON_CORREO, correo):
        raise ErrorCuenta("Escribe un correo electrónico válido.")


def validar_contrasena(contrasena, confirmacion):
    """Comprueba que la contraseña cumpla las reglas y coincida con su confirmación.

    Args:
        contrasena: Contraseña nueva.
        confirmacion: La misma contraseña escrita otra vez.

    Raises:
        ErrorCuenta: Si es corta, no mezcla letras y números o no coincide.
    """
    if len(contrasena) < LONGITUD_MINIMA_CONTRASENA:
        raise ErrorCuenta(f"La contraseña debe tener al menos {LONGITUD_MINIMA_CONTRASENA} caracteres.")
    if EXIGIR_LETRA_Y_NUMERO:
        tiene_letra = re.search(r"[^\W\d_]", contrasena) is not None
        tiene_numero = re.search(r"\d", contrasena) is not None
        if not (tiene_letra and tiene_numero):
            raise ErrorCuenta("La contraseña debe tener letras y números.")
    if contrasena != confirmacion:
        raise ErrorCuenta("Las contraseñas no coinciden.")
