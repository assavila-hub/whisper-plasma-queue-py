# 📖 Manual del Usuario - Whisper AI Queue 2.0

[🇺🇸 English](USER_GUIDE.md) | [🇧🇷 Português (Brasil)](USER_GUIDE_PT.md) | [🇪🇸 Español](USER_GUIDE_ES.md)

Bienvenido al **Manual Completo del Usuario** de **Whisper AI Queue**. Esta guía explica cómo instalar, configurar y utilizar todas las funciones de la aplicación de manera sencilla, incluso para principiantes en Linux.

---

## 📑 Índice
1. [Instalación Fácil en 1 Clic (Para Principiantes)](#1-instalación-fácil-en-1-clic-para-principiantes)
2. [Descripción General de la Interfaz](#2-descripción-general-de-la-interfaz)
3. [Cómo Agregar Archivos y Carpetas](#3-cómo-agregar-archivos-y-carpetas)
4. [Integración con el Botón Derecho del Ratón](#4-integración-con-el-botón-derecho-del-ratón)
5. [Gestión y Reordenación de la Cola](#5-gestión-y-reordenación-de-la-cola)
6. [Modelos Whisper y Modos de Precisión](#6-modelos-whisper-y-modos-de-precisión)
7. [Formatos de Exportación y Estándar de Subtítulos](#7-formatos-de-exportación-y-estándar-de-subtítulos)
8. [Editor Integrado y Vista Previa en Tiempo Real](#8-editor-integrado-y-vista-previa-en-tiempo-real)
9. [Resúmenes con IA Local (Ollama)](#9-resúmenes-con-ia-local-ollama)
10. [Acciones Automáticas Posteriores a la Cola (Suspender / Apagar)](#10-acciones-automáticas-posteriores-a-la-cola-suspender--apagar)
11. [Preguntas Frecuentes y Solución de Problemas](#11-preguntas-frecuentes-y-solución-de-problemas)

---

## 1. Instalación Fácil en 1 Clic (Para Principiantes)

Ofrecemos un instalador automatizado que configura los paquetes del sistema, el entorno virtual de Python, las dependencias y los accesos directos del sistema.

1. Abre la terminal en la carpeta del proyecto.
2. Ejecuta el comando:
   ```bash
   chmod +x setup.sh
   ./setup.sh
   ```
3. Introduce tu contraseña si el sistema te solicita instalar `ffmpeg` y `kdialog`.
4. ¡Listo! La aplicación estará disponible en el **Menú de Aplicaciones** buscando **"Whisper AI"**, o ejecutando `./run.sh`.

---

## 2. Descripción General de la Interfaz

La interfaz está diseñada con un tema oscuro moderno (Catppuccin Mocha):

- **Barra Superior:** Botones de acción (`Agregar Archivos`, `Agregar Carpeta`, `Limpiar Completados`, `Pausar/Reanudar`, `📜 Historial`), selector de **Idioma de la App** (`Español`, `English`, `Português`) y campo de búsqueda rápida.
- **Barra de Resumen de Lote:** Muestra contadores en tiempo real de elementos en espera, procesando y completados, duración total del audio y tiempo restante estimado.
- **Panel de Opciones e IA (Plegable):** Permite configurar modelos Whisper, precisión (Rápido vs Alta Precisión), motor de aceleración (GPU CUDA o CPU), salto de línea en subtítulos (`Máx. Caract./Línea`), `🗣️ Diarización (Hablantes)`, `Perfiles` de configuración, `Prompt Inicial`, `URL/Modelo Ollama` (con actualización `🔄`) y carpeta de destino personalizada.
- **Área Central (Dropzone y Tabla):** Si la cola está vacía, muestra una zona punteada para arrastrar archivos. Con archivos, muestra la tabla interactiva con progreso, velocidad (`x`), tiempo transcurrido, restante (ETA), CPU y RAM.
- **Vista Previa en Tiempo Real:** Muestra el texto reconocido instantáneamente con marcas de tiempo a medida que la IA transcribe.
- **Pie de Página:** Indica el motor activo (`🚀 Motor: CUDA (float16)` o `⚙️ Motor: CPU (int8)`) y el consumo total de hardware.

---

## 3. Cómo Agregar Archivos y Carpetas

Puedes agregar archivos de audio o video de 3 formas:

1. **Arrastrar y Soltar:** Arrastra archivos o carpetas completas directamente a la ventana de la aplicación.
2. **Botones de la Barra Superior:** Haz clic en `➕ Agregar Archivos` o `📁 Agregar Carpeta` para abrir el selector nativo de KDE Plasma.
3. **Menú del Botón Derecho:** Haz clic con el botón derecho en los archivos desde tu gestor de archivos (Dolphin, Nautilus o Nemo).

> **Formatos de Medios Compatibles:**
> - **Video:** `.mp4`, `.mkv`, `.avi`, `.mov`, `.webm`, `.flv`, `.wmv`, `.ts`, `.m4v`, `.3gp`, `.ogv`
> - **Audio:** `.mp3`, `.wav`, `.m4a`, `.aac`, `.flac`, `.ogg`, `.opus`, `.wma`, `.aiff`, `.alac`, `.m4b`

---

## 4. Integración con el Botón Derecho del Ratón

Tras ejecutar el instalador, puedes transcribir archivos directamente desde tu gestor de archivos:

- **KDE Plasma (Dolphin):** Selecciona los archivos ➔ Botón derecho ➔ `Acciones` ➔ `Transcribir con Whisper AI`.
- **GNOME (Nautilus):** Selecciona los archivos ➔ Botón derecho ➔ `Scripts` ➔ `Transcribir con Whisper AI`.
- **Cinnamon (Nemo):** Selecciona los archivos ➔ Botón derecho ➔ `Transcribir con Whisper AI`.

Si la aplicación ya está abierta, los archivos se agregarán automáticamente a la cola existente sin abrir otra ventana.

---

## 5. Gestión y Reordenación de la Cola

- **Ordenación por Columnas:** Haz clic en el encabezado de cualquier columna (**Duración**, **Tamaño**, **Archivo**, etc.) para ordenar la cola. ¡El motor procesará los archivos pendientes **estrictamente en el nuevo orden**!
- **Botones Manuales de Prioridad:** En la columna de acciones rápidas, utiliza `▲` (Subir) y `▼` (Bajar) para cambiar la posición de cualquier elemento en espera.
- **Acciones Rápidas por Fila:**
  - `👁️`: Abre el Visor, Editor y Resumen IA.
  - `📁`: Abre la ubicación del archivo directamente en Dolphin.
  - `📋`: Copia todo el texto de la transcripción al portapapeles.
  - `✕`: Cancela o elimina el elemento de la cola.
  - `🔄`: Reintenta un elemento con error o cancelado sin tener que agregarlo de nuevo.

> **Consejo:** La lectura de duración (`ffprobe`) se ejecuta de forma asíncrona en segundo plano al agregar carpetas grandes, y los cambios en `Opciones e IA` se aplican automáticamente a los elementos pendientes cuando inicia su turno.

---

## 6. Modelos Whisper y Modos de Precisión

En el panel `⚙️ Opciones e IA`, puedes configurar:

- **Modelos Disponibles:**
  - `large-v3-turbo` *(Recomendado)*: Alta velocidad con excelente precisión.
  - `large-v3`: Máxima precisión para audios complejos, acentos o ruido de fondo.
  - `medium` / `small` / `base` / `tiny`: Modelos más ligeros para procesadores modestos.
- **Modos de Precisión:**
  - `⚡ Rápido (Beam 1)`: Máxima velocidad de transcripción.
  - `🎯 Alta Precisión (Beam 5)`: Mayor fidelidad en términos técnicos y vocabulario difícil.
- **Selección de Dispositivo:**
  - `🤖 Automático`: Detecta y selecciona GPU NVIDIA CUDA automáticamente si está disponible, o CPU.
  - `🚀 GPU (CUDA)`: Fuerza el uso de la GPU con aceleración `float16`.
  - `⚙️ CPU`: Inferencia multinúcleo optimizada con cuantización `int8`.
- **Diarización de Hablantes, Perfiles y Prompt Inicial:**
  - `🗣️ Diarización (Hablantes)`: Identificación offline de hablantes (`[Speaker 1]`, `[Speaker 2]`, ...) en todos los formatos exportados.
  - **Perfiles (Presets):** Perfiles integrados (*Meeting PT-BR + AI*, *YouTube Subtitles (42 chars)*, *Fast Podcast*) junto con botones `💾` Guardar y `🗑️` Eliminar para tus propios perfiles.
  - **Prompt Inicial:** Indica nombres propios, siglas o términos técnicos para mejorar la precisión del reconocimiento.

---

## 7. Formatos de Exportación y Estándar de Subtítulos

Whisper AI Queue puede generar múltiples formatos simultáneamente:

- **`.srt` (Subtítulos):** Subtítulos estándar con **Salto Inteligente de Líneas** (máx. 42 caracteres por línea y 2 líneas por bloque, estándar profesional de Netflix/YouTube).
- **`.vtt` (WebVTT):** Formato para reproductores web y HTML5.
- **`.txt` (Texto Plano):** Transcripción continua en párrafos limpios.
- **`.md` (Markdown):** Documento estructurado con encabezado de metadatos y marcas de tiempo interactivas.
- **`.csv` (Hojas de Cálculo):** Tabla estructurada con columnas `[ID, Inicio, Fin, Texto]`.
- **`.json` (Datos Completos):** JSON estructurado con marcas de tiempo por palabra (*Word Timestamps*).

---

## 8. Editor Integrado y Vista Previa en Tiempo Real

Al hacer doble clic en un elemento completado (o hacer clic en `👁️`), se abre el **Visor y Editor**:

- **Contador en Tiempo Real:** Palabras y caracteres contabilizados dinámicamente.
- **Buscar en el Texto:** Campo de búsqueda rápida (`🔍 Buscar`) para localizar palabras clave.
- **Edición y Guardado Directo:** Modifica el texto y haz clic en `💾 Guardar Cambios` para actualizar el archivo activo (`.txt`, `.md`, `.srt` o `.vtt`) en el disco.
- **Copia Rápida:** Botón `📋 Copiar Texto` para enviar todo al portapapeles.
- **Historial Persistente (`📜 Historial`):** Botón en la barra superior para buscar, reabrir, editar o resumir cualquiera de tus últimas 200 transcripciones completadas.

---

## 9. Resúmenes con IA Local (Ollama)

Genera resúmenes ejecutivos, puntos clave y acciones sin enviar datos a internet:

1. Instala Ollama:
   ```bash
   curl -fsSL https://ollama.com/install.sh | sh
   ```
2. Descarga un modelo local (ej: Llama 3.2):
   ```bash
   ollama pull llama3.2
   ```
3. Selecciona la URL y el modelo instalado en el selector **Modelo Ollama** (haz clic en `🔄` para actualizar vía `GET /api/tags`).
4. Abre cualquier transcripción completada en Whisper AI Queue y haz clic en **`🤖 Generar Resumen con IA`**.
5. Las transcripciones largas (> 12.000 caracteres) se resumen automáticamente por etapas (*map-reduce*), y el resumen se guarda como `<nombre_del_archivo>_summary.md`.

---

## 10. Acciones Automáticas Posteriores a la Cola (Suspender / Apagar)

Para colas largas y procesamientos nocturnos, selecciona una opción en **Acción al Finalizar la Cola**:
- `🔔 Reproducir Sonido`: Emite un aviso sonoro al finalizar.
- `😴 Suspender Computadora`: Pone el equipo en suspensión 10 segundos después de terminar.
- `🔌 Apagar Computadora`: Apaga el equipo 10 segundos después de terminar.
- `⚪ Ninguna Acción`: Mantiene el sistema encendido normalmente.

---

## 11. Preguntas Frecuentes y Solución de Problemas

#### ¿Cómo cambio el idioma de la interfaz?
Usa el selector **`🌐 Idioma de la App`** en la barra superior para alternar entre **Español**, **English** y **Português**.

#### ¿Dónde se guardan las configuraciones?
Las preferencias y el historial se guardan en `~/.config/whisper_queue/`.

#### ¿Cómo saber si se está utilizando la GPU?
Revisa la barra inferior de la ventana: cuando la GPU está activa, se muestra `🚀 Motor: CUDA (float16)`.
