"""Parámetros de la herramienta Ficha técnica (matriz bibliográfica).

Para agregar o quitar una columna del Excel basta con editar COLUMNAS_MATRIZ.
"""

# Clave: dato de la ficha. Valor: (encabezado en el Excel, ancho de la columna).
COLUMNAS_MATRIZ = {
    "archivo": ("Archivo", 28),
    "titulo": ("Título", 45),
    "autores": ("Autores", 35),
    "fecha_publicacion": ("Fecha", 12),
    "tipo_documento": ("Tipo de documento", 20),
    "idioma": ("Idioma", 12),
    "revista_o_editorial": ("Revista o editorial", 30),
    "volumen_numero": ("Volumen / número", 16),
    "doi": ("DOI", 28),
    "isbn_issn": ("ISBN / ISSN", 20),
    "institucion": ("Institución", 30),
    "palabras_clave": ("Palabras clave", 35),
    "paginas": ("Páginas", 10),
    "numero_referencias": ("N.º de referencias", 14),
    "resumen": ("Resumen", 60),
    "observaciones": ("Observaciones", 30),
}

TIPOS_DOCUMENTO = (
    "Artículo científico", "Tesis", "Libro", "Capítulo de libro", "Informe",
    "Manual", "Ponencia", "Norma", "Guía", "Otro",
)

# Texto que se envía al modelo: primeras páginas (datos) y últimas (referencias).
PAGINAS_INICIALES = 3
PAGINAS_FINALES = 4
CARACTERES_MAXIMOS_MUESTRA = 40_000
MAXIMO_REFERENCIAS = 60
MAXIMO_ENLACES = 50
TOKENS_FICHA = 6000

# Colección de cada usuario (no se borra sola: solo a voluntad o al crear una matriz nueva).
MAXIMO_ARCHIVOS_COLECCION = 50
LONGITUD_MAXIMA_NOMBRE_COLECCION = 80
SEPARADOR_LISTAS = "; "
NOMBRE_ARCHIVO_EXCEL = "matriz_bibliografica.xlsx"
