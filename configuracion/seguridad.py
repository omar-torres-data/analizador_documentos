"""Reglas de seguridad de las cuentas de usuario."""

# ── Nombre de usuario ──
LONGITUD_MINIMA_USUARIO = 3
LONGITUD_MAXIMA_USUARIO = 30
# Letras (con tildes), números, espacios, punto, guion y guion bajo.
# Permite usar el nombre completo, por ejemplo "Omar Alberto Torres".
PATRON_USUARIO = r"^[\w .-]+$"

# ── Contraseña ──
LONGITUD_MINIMA_CONTRASENA = 6
# True obliga a que la contraseña mezcle letras y números.
EXIGIR_LETRA_Y_NUMERO = False

# ── Códigos de verificación y recuperación (enviados por correo) ──
DIGITOS_CODIGO = 6
MINUTOS_VIGENCIA_CODIGO = 15
MAXIMO_INTENTOS_CODIGO = 5
# True: el registro exige confirmar el correo con un código (requiere servidor de correo).
# False: la cuenta queda activa al crearla y el usuario entra de inmediato.
EXIGIR_VERIFICACION_CORREO = False

# ── Inicio de sesión ──
MAXIMO_INTENTOS_SESION = 5
MINUTOS_BLOQUEO = 10

# ── Cifrado de contraseñas (scrypt, incluido en Python) ──
SCRYPT_N = 2**14
SCRYPT_R = 8
SCRYPT_P = 1
BYTES_SAL = 16
