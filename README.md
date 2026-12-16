# Asistente documental

Aplicación web para trabajar con documentos PDF usando inteligencia artificial: responde
preguntas sobre un documento citando las páginas, genera resúmenes en varios idiomas y
construye la matriz bibliográfica de una colección de documentos.

| | |
|---|---|
| **Autor** | Omar Alberto Torres |
| **Programa** | Maestría en Ciencia de Datos |
| **Fecha** | 10 de diciembre de 2026 |
| **Tecnología** | Python, Streamlit, LangChain, Chroma |

---

## Contenido

1. [Qué hace la aplicación](#qué-hace-la-aplicación)
2. [Cómo se accede](#cómo-se-accede)
3. [Cómo funciona por dentro](#cómo-funciona-por-dentro)
4. [Ejecución en el equipo local](#ejecución-en-el-equipo-local)
5. [Despliegue en Streamlit Community Cloud](#despliegue-en-streamlit-community-cloud)
6. [Configuración](#configuración)
7. [Estructura del proyecto](#estructura-del-proyecto)
8. [Seguridad](#seguridad)
9. [Limitaciones y trabajo futuro](#limitaciones-y-trabajo-futuro)

---

## Qué hace la aplicación

Cada usuario tiene una cuenta propia. La aplicación ofrece tres herramientas, cada una
en su pestaña y **cada una con sus propios documentos**:

| Herramienta | Dónde se suben los PDF | Carpeta |
|---|---|---|
| Preguntas | Menú lateral → **Biblioteca** | `datos/usuarios/<id>/preguntas/` (se indexan) |
| Resumen y traducción | Dentro de la pestaña **Resumen y traducción** | `datos/usuarios/<id>/resumen/` (no se indexan) |
| Ficha técnica | Dentro de la pestaña **Ficha técnica** | `datos/usuarios/<id>/coleccion_bibliografica/` |

Un documento subido para una herramienta no aparece en las otras. Nada se borra sin que
el usuario lo pida.

### 1. Preguntas

Chat sobre el documento elegido en la biblioteca del menú lateral. Al elegirlo, el
asistente adopta el rol que corresponde a su especialidad.

- Un agente decide si la pregunta requiere buscar en el documento. Los saludos o las
  preguntas ajenas al documento se responden sin buscar.
- Las respuestas se basan solo en el contenido del documento y citan las páginas.
- El asistente adapta su enfoque a la especialidad del documento (medicina, derecho
  civil, algoritmos, matemáticas, literatura o general) y muestra advertencias
  profesionales cuando corresponde.
- Recuerda la conversación. **Nueva conversación** empieza de cero.
- Cada respuesta se puede descargar en PDF.

### 2. Resumen y traducción

Trabaja con los PDF subidos en la propia pestaña. Si se sube otro con el mismo nombre,
se actualiza; cada documento se puede eliminar. Ofrece dos tareas:

- **Resumen:** de 1 a 10 páginas. Los documentos largos se resumen primero por bloques
  y luego se integran.
- **Traducción completa:** traduce todo el texto, página por página, sin resumir. El
  resultado marca el número de página del original. Se traduce solo el texto: imágenes,
  tablas complejas y diseño no se copian.

En ambos casos se elige el **idioma** (español, inglés, portugués o francés) y el
**formato** (PDF o Word). Hay dos formas de pedirlo:

- **Con selecciones:** tarea, páginas, idioma y formato, y el botón **Generar**.
- **Con la caja de chat:** se escribe el pedido con palabras propias, por ejemplo
  *"tradúcelo completo al inglés en Word"* o *"resumen de 2 páginas en portugués
  enfocado en la metodología"*. Claude lo convierte en opciones, muestra lo que entendió
  y lo ejecuta. Admite indicaciones extra (enfoque, estilo, terminología) y rangos de
  páginas. Lo que no se mencione se toma de las selecciones. Las preguntas sobre el
  contenido se dirigen a la pestaña Preguntas.

### 3. Ficha técnica (matriz bibliográfica)

Analiza una colección de documentos y entrega un Excel.

1. El usuario crea una **colección con nombre** y le agrega PDF (hasta 50).
2. La aplicación extrae la ficha técnica de cada documento. Combina tres fuentes: los
   metadatos del PDF, la búsqueda de DOI, ISBN/ISSN y enlaces en el texto, y la
   extracción con un modelo de lenguaje.
3. Se descarga un Excel con tres hojas:

| Hoja | Contenido |
|---|---|
| **Matriz bibliográfica** | Una fila por documento: título, autores, fecha, tipo de documento, idioma, revista o editorial, volumen, DOI (con enlace), ISBN/ISSN, institución, palabras clave, páginas, número de referencias, resumen y observaciones |
| **Referencias** | Las referencias bibliográficas citadas en cada documento |
| **Enlaces** | Las direcciones web que aparecen en cada documento |

---

## Cómo se accede

1. Abre la aplicación en el navegador (en la nube o en el equipo local; ver abajo).
2. En la pestaña **Crear cuenta**, escribe un nombre de usuario, tu correo y una
   contraseña de al menos 6 caracteres. Entras de inmediato.
3. Las siguientes veces, inicia sesión con tu usuario o tu correo.

Desde la pantalla de acceso también puedes **recuperar la contraseña**: recibes un código
por correo y defines una nueva (requiere el correo configurado; ver más abajo). Desde el menú lateral, en **Cuenta**, puedes cambiar la
contraseña o cerrar sesión.

Dentro de la aplicación:

| Lugar | Para qué |
|---|---|
| Menú lateral → **Biblioteca** | Documentos de la pestaña Preguntas: agregar PDF y elegir el documento con el que se conversa (el elegido queda resaltado). Si subes una versión nueva con el mismo nombre, puedes **reemplazar** la anterior; con **Eliminar documento** se borran el PDF y sus índices. Nada se borra sin que el usuario lo pida |
| Menú lateral → **Ajustes** | Elegir el modelo de lenguaje y el modo de vectorización |
| Menú lateral → **Cuenta** | Cambiar la contraseña o cerrar sesión |
| Pestañas **Preguntas**, **Resumen y traducción** y **Ficha técnica** | Las tres herramientas |

---

## Cómo funciona por dentro

```
PDF ──► lectura por página (pypdf) ──► fragmentos de 800 caracteres
    ──► vectores (embeddings) ──► base vectorial Chroma (similitud coseno)

Pregunta ──► agente (LangChain) ──► ¿hace falta buscar?
                                     ├─ no ──► responde directamente
                                     └─ sí ──► etapa 1: búsqueda híbrida BM25 + semántica (RRF)
                                               ──► etapa 2: reranker (Voyage rerank-3-lite)
                                               ──► los 3 mejores que superan el umbral
                                               ──► responde citando las páginas
                                               ──► responde citando las páginas
```

- **Modelo de lenguaje:** modelos Claude de Anthropic. Se elige en **Ajustes**; por
  defecto se usa el más rápido y económico.
- **Vectorización:** dos modos, seleccionables en **Ajustes**:

| Modo | Modelo | Clave | Costo |
|---|---|---|---|
| Local | `intfloat/multilingual-e5-small` (abierto, multilingüe) | No | Gratis |
| Voyage AI | `voyage-4` | Sí | Con cuota gratuita |

- **Recuperación en dos etapas:**
  1. **Búsqueda híbrida:** combina BM25, que encuentra palabras exactas como siglas o
     términos técnicos, con la búsqueda semántica, que encuentra por significado. Cada una
     trae 10 candidatos (`K_CANDIDATOS`) y se fusionan con *Reciprocal Rank Fusion*.
  2. **Reranking:** el reranker de Voyage AI (`rerank-3-lite`) reordena **solo esos
     candidatos** y les pone una nota de 0 a 1. Pasan los 3 mejores (`K_FINAL`) con nota
     de al menos 0.5 (`UMBRAL_RELEVANCIA`). Si ninguno la alcanza, el asistente indica que
     no está en el documento.

  El reranker se desactiva con `USAR_RERANKER = False`. Sin él, o si falta
  `VOYAGE_API_KEY` (se avisa en **Ajustes**), se usan los 3 primeros de la búsqueda
  híbrida con sus filtros de relevancia. Con el plan gratuito de Voyage (sin método de
  pago) el límite es de 3 solicitudes por minuto. Si se supera, la app pide esperar un
  minuto. `MODO_DIAGNOSTICO = True` muestra la página y la nota de cada fragmento en un
  desplegable debajo de la respuesta. Los índices y recuperadores se guardan en caché por
  documento y se rehacen al indexarlo, reemplazarlo o eliminarlo.
- **Clasificación:** al cargar un PDF se detectan su especialidad, sus temas y un
  resumen breve. El documento se indexa una sola vez.
- **Cuentas:** SQLite, con contraseñas cifradas mediante `scrypt`.

---

## Ejecución en el equipo local

Requiere Python 3.11 o superior (desarrollado con Python 3.14).

```powershell
git clone <url-del-repositorio>
cd Analizador_Documentos
python -m venv .venv
.\.venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

### Variables de entorno

La aplicación **lee las claves de las variables de entorno**. Ninguna clave está escrita en
el código ni se sube al repositorio.

| Variable | Obligatoria | Uso |
|---|---|---|
| `ANTHROPIC_API_KEY` | Sí | Modelo de lenguaje |
| `VOYAGE_API_KEY` | Solo en modo Voyage AI | Vectorización con Voyage AI |
| `SMTP_USUARIO` | Para enviar correos | Cuenta que envía los códigos |
| `SMTP_CONTRASENA` | Para enviar correos | Contraseña de aplicación de esa cuenta |
| `SMTP_SERVIDOR`, `SMTP_PUERTO` | No | Por defecto `smtp.gmail.com` y `465` |
| `PROVEEDOR_EMBEDDINGS` | No | Modo de vectorización inicial: `local` o `voyage` |

En Windows (luego abre una terminal nueva):

```powershell
setx ANTHROPIC_API_KEY "<tu-clave>"
```

En macOS o Linux: `export ANTHROPIC_API_KEY="<tu-clave>"`.

### Ejecutar

```powershell
streamlit run app.py
```

Abre `http://localhost:8501`. Si no configuraste el correo (`SMTP_*`), en el equipo local
el código de recuperación de contraseña se muestra en pantalla para poder probar.

### Pruebas unitarias

```bash
pip install -r requirements-dev.txt
python -m pytest tests
```

Usan dobles de prueba y no llaman a ninguna API: preprocesamiento, filtro por umbral,
recuperación con y sin reranker, y la herramienta del agente sin fragmentos aprobados.

---

## Despliegue en Streamlit Community Cloud

1. Sube el repositorio a GitHub. El archivo `.gitignore` ya excluye el entorno virtual,
   los datos de los usuarios y los modelos descargados.
2. En [share.streamlit.io](https://share.streamlit.io), elige **Create app**, selecciona
   el repositorio, la rama y el archivo principal `app.py`.
3. En **Advanced settings**, elige la versión de Python y escribe las claves en
   **Secrets**, en formato TOML:

   ```toml
   ANTHROPIC_API_KEY = "<tu-clave>"
   SMTP_USUARIO = "<correo-remitente>"
   SMTP_CONTRASENA = "<contraseña-de-aplicación>"
   # Opcional, solo si usas el modo Voyage AI:
   # VOYAGE_API_KEY = "<tu-clave>"
   ```

   Escribe cada clave en el nivel superior, sin secciones como `[general]`. Al arrancar,
   la aplicación copia estos valores a **variables de entorno**, así que funciona igual
   que en el equipo local, sin cambiar el código.

4. Pulsa **Deploy**. La aplicación queda en una dirección del tipo
   `https://<nombre-de-la-app>.streamlit.app`.

**Antes de desplegar:**

- **Correo (`SMTP_*`), opcional.** Crear cuentas no lo necesita. Solo se usa para
  recuperar la contraseña olvidada: en la nube el código nunca se muestra en pantalla.
  Para Gmail se usa una *contraseña de aplicación* de una cuenta dedicada a la aplicación.
- En `configuracion/correo.py`, deja `MOSTRAR_CODIGO_SIN_CORREO = False`.
- El modelo local de vectorización se descarga la primera vez (unos 470 MB). Si el
  servidor se queda sin memoria, usa el modo Voyage AI.

---

## Configuración

Todo lo que se puede ajustar está en la carpeta `configuracion/`, sin tocar el resto del
código:

| Archivo | Qué se cambia |
|---|---|
| `modelos.py` | Modelos de lenguaje disponibles y modos de vectorización (agregar un modelo = una línea) |
| `parametros.py` | Nombre de la aplicación, tamaño de los fragmentos, búsqueda en dos etapas (candidatos, pesos, reranker, umbral, fragmentos finales) y modo diagnóstico |
| `resumen.py` | Tareas, idiomas, extensión de los resúmenes y parámetros de la traducción |
| `ficha_tecnica.py` | Columnas del Excel y límite de documentos por colección |
| `seguridad.py` | Reglas de contraseñas, vigencia de los códigos e intentos de inicio de sesión |
| `correo.py` | Textos de los correos y modo de prueba sin servidor de correo |
| `especialidades.py` | Especialidades del asistente y sus advertencias |
| `rutas.py` | Carpetas de datos |
| `entorno.py` | Variables de entorno requeridas |

La apariencia (colores y tipografías) está en `.streamlit/config.toml`.

---

## Estructura del proyecto

```
app.py                  Punto de entrada: pantalla de acceso o aplicación con 3 pestañas
requirements.txt        Dependencias
requirements-dev.txt    Dependencias de desarrollo (pytest)
tests/                  Pruebas unitarias con dobles de prueba

configuracion/          Valores ajustables (ver la tabla anterior)

nucleo/                 Lógica de la aplicación, independiente de la interfaz
  documentos/           Lectura de PDF, fragmentación, clasificación e indexación
  ia/                   Creación del modelo de lenguaje y de los embeddings
  preguntas/            Agente, herramienta de búsqueda, instrucciones y conversación
    recuperacion/       Búsqueda híbrida, rerankers, filtro por umbral y fábrica de recuperadores
  resumen/              Resúmenes, traducción completa e interpretación de pedidos
  ficha/                Colección bibliográfica, metadatos, DOI/enlaces y ficha técnica
  exportacion/          Archivos PDF, Word y Excel
  usuarios/             Registro, inicio de sesión, recuperación y repositorio de datos

interfaz/               Interfaz en Streamlit
  acceso/               Iniciar sesión, crear cuenta, confirmar correo, recuperar contraseña
  barra_lateral/        Biblioteca, selector de documento, ajustes y cuenta
  pestanas/             Preguntas, Resumen y traducción, y Ficha técnica
  componentes/          Logotipo, encabezado y avisos

datos/                  Se crea al usar la app (no se sube a GitHub)
  usuarios.db           Cuentas de usuario
  usuarios/<id>/        preguntas/, base_vectorial/, resumen/ y coleccion_bibliografica/
```

Principios de diseño:

- Cada función hace una sola tarea y cada archivo tiene una sola responsabilidad.
- `nucleo/` no depende de Streamlit, así que puede reutilizarse con otra interfaz.
- El acceso a los datos de usuarios pasa por una interfaz (`RepositorioUsuarios`). Cambiar
  de base de datos solo exige una nueva implementación.
- Los modelos, idiomas, formatos y columnas se registran en un solo lugar, así que
  agregar uno no obliga a modificar el resto.

---

## Seguridad

- Las claves se leen de variables de entorno (o de *Secrets* en la nube). Nunca están en
  el código.
- Las contraseñas se guardan cifradas con `scrypt` y sal aleatoria.
- Los códigos de recuperación se guardan cifrados, vencen en 15 minutos y admiten 5
  intentos.
- La confirmación del correo al registrarse y las reglas de la contraseña se activan o
  ajustan en `configuracion/seguridad.py` (hoy: sin confirmación y mínimo 6 caracteres).
- Tras 5 intentos fallidos de inicio de sesión, la cuenta se bloquea 10 minutos.
- Los mensajes de error no revelan si un usuario o correo existe.
- Cada usuario solo ve sus propios documentos y colecciones.

---

## Limitaciones y trabajo futuro

- **Almacenamiento en la nube.** En Streamlit Community Cloud el disco no es permanente:
  al reiniciar la aplicación se pierden las cuentas, los documentos y las colecciones. El
  siguiente paso es guardar los datos en una base de datos externa (PostgreSQL).
- **Base de datos para documentos y colecciones.** Hoy solo las cuentas están en la base
  de datos. Los documentos y las colecciones bibliográficas se guardan en carpetas.
- **Sesión.** Al recargar el navegador hay que iniciar sesión de nuevo.
- **PDF escaneados.** No se procesan los PDF sin texto digital. Hay que aplicarles OCR
  antes de cargarlos.
- **Migración.** Está prevista una versión en Django con PostgreSQL.
