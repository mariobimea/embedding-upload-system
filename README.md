# Subida Petete - Qdrant Document Processor

Este proyecto replica el flujo de n8n para procesar documentos JSON, generar embeddings con OpenAI y subirlos a Qdrant.

---

## 🖥️ Configuración en Nuevo Ordenador

### 📦 Archivos que necesitas transferir

#### **Archivos GRANDES (transferir por USB - ~8 GB total):**
1. **embeddings_json1_completo.pkl.gz** (347 MB) - 159,077 chunks
2. **embeddings_json2_completo.pkl** (2.8 GB) - 103,487 chunks
3. **embeddings_json4_completo.pkl** (4.8 GB) - 178,829 chunks

> **Importante:** El archivo `.pkl.gz` se descomprime automáticamente al usarlo. NO necesitas el archivo `.pkl` sin comprimir.

#### **Repositorio (clonar con git):**
```bash
git clone <url-del-repositorio>
cd subida-petete
```

### 🔧 Pasos de instalación en el nuevo ordenador

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd subida-petete
   ```

2. **Copiar archivos .pkl desde USB**
   - Copiar los 3 archivos .pkl/.pkl.gz a la raíz del proyecto

3. **Crear archivo de configuración**
   ```bash
   cp .env.example .env
   # Editar .env con tus credenciales reales
   ```

4. **Instalar dependencias de Python**
   ```bash
   pip install -r requirements.txt
   ```

5. **Verificar conexión con Qdrant**
   ```bash
   python check_collection.py
   ```

### 📊 Comandos para subir los embeddings

**Orden recomendado de subida:**

```bash
# 1. JSON 1 (sin offset) - 159,077 chunks
python upload_saved_embeddings.py embeddings_json1_completo.pkl.gz --batch-size 25

# 2. JSON 2 (offset +200000) - 103,487 chunks
python upload_saved_embeddings.py embeddings_json2_completo.pkl --batch-size 25 --id-offset 200000

# 3. JSON 4 (offset +400000) - 178,829 chunks
python upload_saved_embeddings.py embeddings_json4_completo.pkl --batch-size 25 --id-offset 400000
```

**Total a subir: 441,393 chunks**

### ⚙️ Parámetros importantes

- `--batch-size 25`: Tamaño de lote recomendado para estabilidad
- `--id-offset`: Evita colisiones de IDs entre archivos
  - JSON 1: Sin offset (IDs: 0-159076)
  - JSON 2: `--id-offset 200000` (IDs: 200000-303486)
  - JSON 4: `--id-offset 400000` (IDs: 400000-578828)
- `--force-recreate`: ⚠️ ELIMINA la colección existente (usar solo al inicio)

### 🏗️ Arquitectura del Proyecto

- **[document_processor.py](document_processor.py)**: Procesa JSON y crea chunks de texto
- **[embeddings_generator.py](embeddings_generator.py)**: Genera embeddings con OpenAI API
- **[qdrant_uploader.py](qdrant_uploader.py)**: Gestiona conexión y subida a Qdrant
- **[upload_saved_embeddings.py](upload_saved_embeddings.py)**: Script principal para subir embeddings pre-calculados
- **[config.py](config.py)**: Configuración desde variables de entorno (.env)

### 📋 Variables de entorno requeridas (.env)

```bash
OPENAI_API_KEY=sk-...
QDRANT_URL=https://tu-instancia.qdrant.io
QDRANT_API_KEY=tu-api-key-qdrant
QDRANT_COLLECTION_NAME=documents
EMBEDDING_MODEL=text-embedding-3-small
MAX_CHUNK_LENGTH=1200
```

---

## 🚀 Instalación

1. **Instalar dependencias:**
```bash
pip install -r requirements.txt
```

2. **Configurar variables de entorno:**
```bash
cp .env.example .env
# Editar .env con tus API keys
```

Variables requeridas en `.env`:
- `OPENAI_API_KEY`: Tu API key de OpenAI
- `QDRANT_URL`: URL de tu instancia Qdrant (por defecto: http://localhost:6333)
- `QDRANT_API_KEY`: API key de Qdrant (opcional, para Qdrant Cloud)
- `QDRANT_COLLECTION_NAME`: Nombre de la colección (por defecto: documents)
- `EMBEDDING_MODEL`: Modelo de OpenAI (por defecto: text-embedding-3-small)
- `MAX_CHUNK_LENGTH`: Longitud máxima de chunks (por defecto: 1200)

## 📖 Uso

### Comando básico:
```bash
python main.py mi_archivo.json
```

### Opciones avanzadas:
```bash
# Recrear colección (elimina datos existentes)
python main.py mi_archivo.json --force-recreate

# Cambiar tamaño de lotes
python main.py mi_archivo.json --batch-size 50

# Modo de prueba (sin subir a Qdrant)
python main.py mi_archivo.json --dry-run
```

## 🔄 Scripts Disponibles

### 1. Generar Embeddings
```bash
python generate_and_save_embeddings.py <archivo.json> --output <nombre_salida> --batch-size 50
```

### 2. Subir Embeddings Guardados
```bash
python upload_saved_embeddings.py <archivo.pkl> --batch-size 25 [--id-offset OFFSET] [--force-recreate]
```

**Opciones importantes:**
- `--batch-size`: Tamaño del lote para subida (recomendado: 25 para estabilidad)
- `--id-offset`: Offset de IDs para evitar colisiones (JSON 2: 200000, JSON 4: 400000)
- `--force-recreate`: Recrear colección (¡ELIMINA DATOS EXISTENTES!)

### 3. Verificar Estado de Colección
```bash
python check_collection.py
```

## 📁 Formato del JSON

El archivo JSON debe contener un array de objetos con estos campos:

```json
[
  {
    "NºConsulta": "12345",
    "Órgano": "Tribunal Supremo",
    "Fecha_salida": "2024-01-15",
    "Normativa": "Ley 1/2024",
    "Descripción_de_hechos": "Descripción detallada...",
    "Cuestión_planteada": "¿Es legal...?",
    "Contestación_completa": "Respuesta completa...",
    "Página": "Página 123"
  }
]
```

## 📊 Archivos de Embeddings

Los archivos `.pkl` contienen embeddings pre-calculados:
- **embeddings_json1_completo.pkl**: 159,077 chunks (JSON 1)
- **embeddings_json2_completo.pkl**: 103,487 chunks (JSON 2, offset +200000)
- **embeddings_json4_completo.pkl**: 178,829 chunks (JSON 4, offset +400000)

**Total: 441,393 chunks para subir a Qdrant**

## 🔧 Arquitectura

- **`document_processor.py`**: Procesa JSON y crea chunks (replica lógica de n8n)
- **`embeddings_generator.py`**: Genera embeddings con OpenAI
- **`qdrant_uploader.py`**: Gestiona subida a Qdrant
- **`main.py`**: Orquestador principal
- **`config.py`**: Configuración desde variables de entorno

## 📊 Salida

El script mostrará:
- ✓ Número de chunks generados
- ✓ Tiempo de generación de embeddings
- ✓ Información de subida a Qdrant
- ✓ Estadísticas finales de la colección

## 🔍 Búsqueda

Una vez subidos los documentos, puedes buscar usando el cliente de Qdrant o implementar una función de búsqueda personalizada.