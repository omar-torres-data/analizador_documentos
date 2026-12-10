"""Datos que el propio PDF guarda: título, autor, fecha y número de páginas."""

from pypdf import PdfReader


def convertir_fecha_pdf(valor):
    """Convierte una fecha del PDF ("D:20210315...") en texto AAAA-MM-DD.

    Args:
        valor: Fecha en el formato de los PDF.

    Returns:
        str: Fecha legible o cadena vacía.
    """
    texto = str(valor or "").replace("D:", "")
    if len(texto) >= 8 and texto[:8].isdigit():
        return f"{texto[0:4]}-{texto[4:6]}-{texto[6:8]}"
    if len(texto) >= 4 and texto[:4].isdigit():
        return texto[:4]
    return ""


def leer_metadatos(ruta):
    """Lee los metadatos del PDF.

    Args:
        ruta: Path del PDF.

    Returns:
        dict: Claves titulo, autor, fecha y paginas (texto vacío si falta).
    """
    lector = PdfReader(ruta)
    datos = lector.metadata or {}
    return {
        "titulo": str(datos.get("/Title", "") or "").strip(),
        "autor": str(datos.get("/Author", "") or "").strip(),
        "fecha": convertir_fecha_pdf(datos.get("/CreationDate", "")),
        "paginas": len(lector.pages),
    }
