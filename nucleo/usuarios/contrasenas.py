"""Cifrado y comprobación de contraseñas con scrypt (incluido en Python)."""

import hashlib
import hmac
import secrets

from configuracion.seguridad import BYTES_SAL, SCRYPT_N, SCRYPT_P, SCRYPT_R

PREFIJO = "scrypt"


def derivar(contrasena, sal, n, r, p):
    """Calcula el hash scrypt de una contraseña.

    Args:
        contrasena: Contraseña en texto.
        sal: Bytes aleatorios propios de esta contraseña.
        n: Costo de CPU y memoria.
        r: Tamaño de bloque.
        p: Paralelismo.

    Returns:
        bytes: Hash de 32 bytes.
    """
    return hashlib.scrypt(
        contrasena.encode("utf-8"), salt=sal, n=n, r=r, p=p, maxmem=64 * 1024 * 1024, dklen=32
    )


def cifrar_contrasena(contrasena):
    """Cifra una contraseña para guardarla.

    Args:
        contrasena: Contraseña en texto.

    Returns:
        str: "scrypt$n$r$p$sal$hash" (sal y hash en hexadecimal).
    """
    sal = secrets.token_bytes(BYTES_SAL)
    resultado = derivar(contrasena, sal, SCRYPT_N, SCRYPT_R, SCRYPT_P)
    return f"{PREFIJO}${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${sal.hex()}${resultado.hex()}"


def verificar_contrasena(contrasena, guardado):
    """Comprueba una contraseña contra su hash guardado.

    Args:
        contrasena: Contraseña escrita por el usuario.
        guardado: Texto producido por cifrar_contrasena.

    Returns:
        bool: True si coincide.
    """
    partes = guardado.split("$")
    if len(partes) != 6 or partes[0] != PREFIJO:
        return False
    n, r, p = int(partes[1]), int(partes[2]), int(partes[3])
    calculado = derivar(contrasena, bytes.fromhex(partes[4]), n, r, p)
    return hmac.compare_digest(calculado, bytes.fromhex(partes[5]))
