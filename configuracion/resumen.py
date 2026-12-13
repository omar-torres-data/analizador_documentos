"""Parámetros de la herramienta Resumen y traducción.

Para agregar un idioma basta con una línea en IDIOMAS_RESUMEN.
"""

# Tareas que ofrece la pestaña. Clave interna: nombre visible.
TAREAS = {
    "resumen": "Resumen",
    "traduccion": "Traducción completa",
}
TAREA_POR_DEFECTO = "resumen"

# Clave: código del idioma. Valor: nombre visible (también se usa en las instrucciones al modelo).
IDIOMAS_RESUMEN = {
    "es": "Español",
    "en": "Inglés",
    "pt": "Portugués",
    "fr": "Francés",
}
IDIOMA_POR_DEFECTO = "es"

# Extensión del resumen, en páginas.
PAGINAS_MINIMAS = 1
PAGINAS_MAXIMAS = 10
PAGINAS_POR_DEFECTO = 2
PALABRAS_POR_PAGINA = 450

# Cálculo del límite de respuesta: palabras × tokens por palabra + margen.
TOKENS_POR_PALABRA = 2.0
MARGEN_TOKENS = 800

# Documentos largos: se resumen por bloques y luego se unen los resúmenes parciales.
CARACTERES_POR_BLOQUE = 300_000
TOKENS_RESUMEN_PARCIAL = 3000

# Traducción completa: se traduce página por página.
TOKENS_TRADUCCION_PAGINA = 8000
# Páginas que se traducen al mismo tiempo (llamadas en paralelo).
PAGINAS_EN_PARALELO = 4

# Mensajes escritos en la caja de chat de la pestaña.
LONGITUD_MAXIMA_PEDIDO = 1000
TOKENS_INTERPRETACION = 1000
