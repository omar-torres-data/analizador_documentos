"""Fragmentación de documentos en trozos aptos para la búsqueda semántica."""

from langchain_text_splitters import RecursiveCharacterTextSplitter

from configuracion.parametros import SOLAPAMIENTO, TAMANO_FRAGMENTO


def fragmentar(documentos):
    """Divide los documentos en fragmentos que conservan su metadata.

    Args:
        documentos: Lista de Document, normalmente uno por página.

    Returns:
        list[Document]: Fragmentos de como máximo TAMANO_FRAGMENTO caracteres,
            con SOLAPAMIENTO caracteres compartidos entre fragmentos vecinos.
    """
    divisor = RecursiveCharacterTextSplitter(
        chunk_size=TAMANO_FRAGMENTO,
        chunk_overlap=SOLAPAMIENTO,
    )
    return divisor.split_documents(documentos)


def crear_ids_fragmentos(fragmentos, huella):
    """Crea un id propio y estable para cada fragmento.

    El id combina la huella del archivo, la página y la posición del fragmento,
    de modo que indexar dos veces el mismo documento no genera duplicados.

    Args:
        fragmentos: Fragmentos devueltos por fragmentar.
        huella: Hash SHA-256 del contenido del archivo.

    Returns:
        list[str]: Un id por fragmento, en el mismo orden.
    """
    ids = []
    posicion = 0
    for fragmento in fragmentos:
        pagina = fragmento.metadata.get("pagina", 0)
        ids.append(f"{huella[:16]}-p{pagina}-f{posicion}")
        posicion = posicion + 1
    return ids
