# Subida Petete - Qdrant Document Processor

Este proyecto replica el flujo de n8n para procesar documentos JSON, generar embeddings con OpenAI y subirlos a Qdrant.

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