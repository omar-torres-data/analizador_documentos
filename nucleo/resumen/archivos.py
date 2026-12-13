"""PDF de la pestaña Resumen: se guardan en su propia carpeta y no se indexan."""

from pathlib import Path

from nucleo.documentos.lector_pdf import contar_paginas


def guardar_pdf_resumen(carpeta, nombre_archivo, contenido):
    """Guarda un PDF para resumir; si ya hay uno con ese nombre, lo actualiza.

    Args:
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: Nombre original del archivo.
        contenido: Bytes del PDF.

    Returns:
        tuple[str, bool]: Nombre guardado y True si reemplazó una versión anterior.
    """
    carpeta.mkdir(parents=True, exist_ok=True)
    ruta = carpeta / Path(nombre_archivo).name
    reemplazo = ruta.exists() and ruta.read_bytes() != contenido
    ruta.write_bytes(contenido)
    return ruta.name, reemplazo


def listar_pdf_resumen(carpeta):
    """Nombres de los PDF para resumir, ordenados sin distinguir mayúsculas.

    Args:
        carpeta: Carpeta de resumen del usuario.

    Returns:
        list[str]: Nombres de archivo.
    """
    if not carpeta.exists():
        return []
    nombres = []
    for ruta in carpeta.glob("*.pdf"):
        nombres.append(ruta.name)
    nombres.sort(key=str.lower)
    return nombres


def contar_paginas_resumen(carpeta, nombre_archivo):
    """Número de páginas de un PDF de la carpeta de resumen.

    Args:
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: Nombre del PDF.

    Returns:
        int: Páginas del documento.
    """
    with open(carpeta / Path(nombre_archivo).name, "rb") as archivo:
        return contar_paginas(archivo)


def eliminar_pdf_resumen(carpeta, nombre_archivo):
    """Elimina un PDF de la carpeta de resumen (solo cuando el usuario lo pide).

    Args:
        carpeta: Carpeta de resumen del usuario.
        nombre_archivo: Nombre del PDF.
    """
    (carpeta / Path(nombre_archivo).name).unlink(missing_ok=True)
