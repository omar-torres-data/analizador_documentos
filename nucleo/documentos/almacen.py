"""Acceso a la base vectorial Chroma: una colección por documento."""

import re
import unicodedata

import chromadb
from langchain_chroma import Chroma

PREFIJO_COLECCION = "doc_"
LONGITUD_MINIMA_NOMBRE = 3
LONGITUD_MAXIMA_NOMBRE = 512
ESPACIO_DISTANCIA = {"hnsw:space": "cosine"}


def normalizar_nombre_coleccion(texto):
    """Convierte un texto en un nombre de colección válido para Chroma.

    Reglas de Chroma: de 3 a 512 caracteres; solo letras sin tilde, números,
    punto, guion y guion bajo; debe empezar y terminar con letra o número;
    sin dos puntos seguidos.

    Args:
        texto: Texto de partida, por ejemplo "Derecho civil – Código 2024".

    Returns:
        str: Nombre válido, por ejemplo "Derecho_civil_Codigo_2024".
    """
    # Quitar tildes y diacríticos: "Código" -> "Codigo".
    descompuesto = unicodedata.normalize("NFKD", texto)
    sin_tildes = ""
    for caracter in descompuesto:
        if not unicodedata.combining(caracter):
            sin_tildes = sin_tildes + caracter
    # Reemplazar cualquier carácter no permitido (incluidos espacios) por guion bajo.
    nombre = re.sub(r"[^A-Za-z0-9._-]+", "_", sin_tildes)
    nombre = re.sub(r"\.{2,}", ".", nombre)
    # Debe empezar y terminar con un carácter alfanumérico.
    nombre = nombre.strip("._-")
    if len(nombre) > LONGITUD_MAXIMA_NOMBRE:
        nombre = nombre[:LONGITUD_MAXIMA_NOMBRE].rstrip("._-")
    while len(nombre) < LONGITUD_MINIMA_NOMBRE:
        nombre = nombre + "0"
    return nombre


def nombre_coleccion_documento(huella):
    """Construye el nombre de la colección de un documento a partir de su huella.

    Args:
        huella: Hash SHA-256 (hexadecimal) del contenido del archivo.

    Returns:
        str: Nombre de colección, por ejemplo "doc_3fa91c0b7e2d4a18".
    """
    return normalizar_nombre_coleccion(PREFIJO_COLECCION + huella[:24])


def crear_cliente(ruta):
    """Crea el cliente persistente de Chroma sobre una carpeta.

    Args:
        ruta: Carpeta donde Chroma guarda sus datos (persist_directory).

    Returns:
        chromadb.ClientAPI: Cliente persistente.
    """
    ruta.mkdir(parents=True, exist_ok=True)
    return chromadb.PersistentClient(path=str(ruta))


def abrir_base(cliente, nombre_coleccion, embeddings, metadatos=None):
    """Crea o abre una colección como base vectorial de LangChain.

    Args:
        cliente: Cliente persistente de Chroma.
        nombre_coleccion: Nombre válido de la colección.
        embeddings: Función de embeddings (VoyageAIEmbeddings).
        metadatos: Metadatos adicionales de la colección (solo al crearla).

    Returns:
        Chroma: Base vectorial lista para buscar o agregar documentos.
    """
    metadatos_coleccion = dict(ESPACIO_DISTANCIA)
    if metadatos:
        metadatos_coleccion.update(metadatos)
    return Chroma(
        collection_name=nombre_coleccion,
        embedding_function=embeddings,
        client=cliente,
        collection_metadata=metadatos_coleccion,
    )


def obtener_coleccion(cliente, nombre_coleccion):
    """Devuelve una colección existente o None si no existe.

    Args:
        cliente: Cliente persistente de Chroma.
        nombre_coleccion: Nombre de la colección buscada.

    Returns:
        chromadb.Collection | None: La colección, o None.
    """
    for coleccion in cliente.list_collections():
        if coleccion.name == nombre_coleccion:
            return coleccion
    return None


def esta_completa(coleccion):
    """Indica si una colección terminó de indexarse.

    Al crear la colección se guarda en sus metadatos cuántos fragmentos debe
    tener; si la indexación se interrumpió, el conteo real no coincide.

    Args:
        coleccion: Colección de Chroma.

    Returns:
        bool: True si contiene todos los fragmentos esperados.
    """
    metadatos = coleccion.metadata or {}
    esperados = metadatos.get("fragmentos")
    if not esperados:
        return False
    return coleccion.count() == esperados


def eliminar_coleccion(cliente, nombre_coleccion):
    """Elimina una colección si existe (por ejemplo, una indexación incompleta).

    Args:
        cliente: Cliente persistente de Chroma.
        nombre_coleccion: Nombre de la colección.
    """
    if obtener_coleccion(cliente, nombre_coleccion) is not None:
        cliente.delete_collection(nombre_coleccion)


def obtener_fuente(documento):
    """Devuelve el nombre del archivo de un registro de documento (para ordenar).

    Args:
        documento: Diccionario devuelto por listar_documentos.

    Returns:
        str: Nombre del archivo en minúsculas.
    """
    return documento["fuente"].lower()


def listar_documentos(cliente):
    """Lista los documentos indexados por completo, con su perfil.

    Args:
        cliente: Cliente persistente de Chroma.

    Returns:
        list[dict]: Un diccionario por documento con las claves coleccion,
            fuente, especialidad, temas, resumen, paginas y fragmentos,
            ordenado por nombre de archivo.
    """
    documentos = []
    for coleccion in cliente.list_collections():
        if not coleccion.name.startswith(PREFIJO_COLECCION):
            continue
        if not esta_completa(coleccion):
            continue
        metadatos = coleccion.metadata or {}
        documentos.append(
            {
                "coleccion": coleccion.name,
                "fuente": metadatos.get("fuente", coleccion.name),
                # "rol_sugerido" es el nombre que usaban los documentos indexados antes.
                "especialidad": metadatos.get("especialidad") or metadatos.get("rol_sugerido", ""),
                "temas": metadatos.get("temas", ""),
                "resumen": metadatos.get("resumen", ""),
                "paginas": metadatos.get("paginas", 0),
                "fragmentos": metadatos.get("fragmentos", 0),
            }
        )
    documentos.sort(key=obtener_fuente)
    return documentos
