#!/usr/bin/env python3
"""
Script to generate embeddings and save them to disk WITHOUT uploading to Qdrant.
This prevents losing money if the upload fails.
"""
import argparse
import sys
import logging
import time
import json
import pickle
from pathlib import Path

from config import Config
from document_processor import DocumentProcessor
from embeddings_generator import EmbeddingsGenerator

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def save_embeddings(chunks_with_embeddings, output_file):
    """Save embeddings to disk in both JSON and pickle formats."""
    output_path = Path(output_file)

    # Save as pickle (more efficient for large data)
    pickle_path = output_path.with_suffix('.pkl')
    with open(pickle_path, 'wb') as f:
        pickle.dump(chunks_with_embeddings, f)
    logger.info(f"✓ Saved embeddings to pickle: {pickle_path}")

    # Save metadata as JSON (human readable)
    json_path = output_path.with_suffix('.json')
    metadata_only = []
    for chunk in chunks_with_embeddings:
        metadata_only.append({
            'id': chunk['id'],
            'text': chunk['text'][:200] + '...' if len(chunk['text']) > 200 else chunk['text'],
            'metadata': chunk['metadata'],
            'embedding_length': len(chunk['embedding'])
        })

    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({
            'total_chunks': len(chunks_with_embeddings),
            'embedding_model': Config.EMBEDDING_MODEL,
            'embedding_dimension': len(chunks_with_embeddings[0]['embedding']),
            'chunks': metadata_only
        }, f, ensure_ascii=False, indent=2)
    logger.info(f"✓ Saved metadata to JSON: {json_path}")

    return pickle_path, json_path


def main():
    parser = argparse.ArgumentParser(
        description='Generate embeddings and save them to disk (no Qdrant upload)'
    )
    parser.add_argument(
        'json_file',
        help='Path to the JSON file containing documents'
    )
    parser.add_argument(
        '--output',
        default=None,
        help='Output file prefix (default: auto-generated from input filename)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=100,
        help='Batch size for processing (default: 100)'
    )

    args = parser.parse_args()

    try:
        # Validate configuration
        logger.info("🔧 Validating configuration...")
        Config.validate()

        # Check if JSON file exists
        json_file_path = Path(args.json_file)
        if not json_file_path.exists():
            logger.error(f"❌ JSON file not found: {json_file_path}")
            sys.exit(1)

        # Generate output filename if not provided
        if args.output:
            output_prefix = args.output
        else:
            output_prefix = f"embeddings_{json_file_path.stem}"

        logger.info(f"📄 Processing file: {json_file_path}")

        # Step 1: Process documents and create chunks
        logger.info("📚 Step 1: Processing documents and creating chunks...")
        processor = DocumentProcessor(max_length=Config.MAX_CHUNK_LENGTH)
        chunks = processor.process_json_file(str(json_file_path))

        if not chunks:
            logger.warning("⚠️  No valid chunks were generated from the JSON file")
            sys.exit(1)

        logger.info(f"✓ Generated {len(chunks)} chunks from documents")

        # Step 2: Generate embeddings
        logger.info("🧠 Step 2: Generating embeddings...")
        embeddings_gen = EmbeddingsGenerator()

        start_time = time.time()
        chunks_with_embeddings = embeddings_gen.generate_embeddings(
            chunks,
            batch_size=args.batch_size
        )
        embedding_time = time.time() - start_time

        logger.info(f"✓ Generated embeddings in {embedding_time:.2f} seconds")

        # Step 3: Save to disk
        logger.info("💾 Step 3: Saving embeddings to disk...")
        pickle_path, json_path = save_embeddings(chunks_with_embeddings, output_prefix)

        # Summary
        logger.info("📊 Summary:")
        logger.info(f"  - Input file: {json_file_path}")
        logger.info(f"  - Total chunks: {len(chunks_with_embeddings)}")
        logger.info(f"  - Embedding model: {Config.EMBEDDING_MODEL}")
        logger.info(f"  - Embedding dimension: {len(chunks_with_embeddings[0]['embedding'])}")
        logger.info(f"  - Processing time: {embedding_time:.2f} seconds")
        logger.info(f"  - Saved to: {pickle_path}")
        logger.info(f"  - Metadata: {json_path}")

        logger.info("🎉 Embeddings generated and saved successfully!")
        logger.info("💡 Use 'upload_saved_embeddings.py' to upload to Qdrant when ready")

    except KeyboardInterrupt:
        logger.info("❌ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()