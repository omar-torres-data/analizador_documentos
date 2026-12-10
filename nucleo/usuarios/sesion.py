"""Caso de uso: iniciar sesión con bloqueo tras varios intentos fallidos."""

from configuracion.seguridad import EXIGIR_VERIFICACION_CORREO, MAXIMO_INTENTOS_SESION, MINUTOS_BLOQUEO
from nucleo.usuarios.contrasenas import verificar_contrasena
from nucleo.usuarios.entidades import CuentaSinVerificar, ErrorCuenta
from nucleo.usuarios.tiempo import dentro_de, minutos_restantes, ya_paso
from nucleo.usuarios.validaciones import normalizar

MENSAJE_CREDENCIALES = "Usuario o contraseña incorrectos."


def comprobar_bloqueo(cuenta):
    """Impide entrar si la cuenta está bloqueada por intentos fallidos.

    Args:
        cuenta: Cuenta que intenta entrar.

    Raises:
        ErrorCuenta: Si el bloqueo sigue vigente.
    """
    if cuenta.bloqueado_hasta and not ya_paso(cuenta.bloqueado_hasta):
        minutos = minutos_restantes(cuenta.bloqueado_hasta)
        raise ErrorCuenta(f"Demasiados intentos fallidos. Vuelve a intentarlo en {minutos} minutos.")


def registrar_intento_fallido(repositorio, cuenta):
    """Suma un intento fallido y bloquea la cuenta al llegar al máximo.

    Args:
        repositorio: RepositorioUsuarios.
        cuenta: Cuenta con la contraseña equivocada.
    """
    intentos = cuenta.intentos_fallidos + 1
    if intentos >= MAXIMO_INTENTOS_SESION:
        repositorio.registrar_fallo(cuenta.id, 0, dentro_de(MINUTOS_BLOQUEO))
    else:
        repositorio.registrar_fallo(cuenta.id, intentos, None)


def iniciar_sesion(repositorio, identificador, contrasena):
    """Comprueba usuario (o correo) y contraseña.

    El mensaje de error es el mismo si el usuario no existe o la contraseña
    es incorrecta, para no revelar qué cuentas existen.

    Args:
        repositorio: RepositorioUsuarios.
        identificador: Nombre de usuario o correo.
        contrasena: Contraseña escrita.

    Returns:
        Usuario: Datos públicos del usuario que entra.

    Raises:
        CuentaSinVerificar: Si se exige confirmar el correo y la cuenta aún no lo hizo.
        ErrorCuenta: Si los datos son incorrectos o la cuenta está bloqueada.
    """
    cuenta = repositorio.buscar_por_nombre_o_correo(normalizar(identificador))
    if cuenta is None:
        raise ErrorCuenta(MENSAJE_CREDENCIALES)
    comprobar_bloqueo(cuenta)
    if not verificar_contrasena(contrasena, cuenta.hash_contrasena):
        registrar_intento_fallido(repositorio, cuenta)
        raise ErrorCuenta(MENSAJE_CREDENCIALES)

    repositorio.reiniciar_fallos(cuenta.id)
    if EXIGIR_VERIFICACION_CORREO and not cuenta.verificado:
        raise CuentaSinVerificar(cuenta.id)
    return cuenta.a_usuario()
