#!/usr/bin/env python3
"""
Main orchestrator script - Processes JSON documents and uploads to Qdrant.
This replicates your n8n workflow functionality.

Usage:
    python main.py <json_file_path> [--force-recreate] [--batch-size 100]
"""
import argparse
import sys
import logging
import time
from pathlib import Path

from config import Config
from document_processor import DocumentProcessor
from embeddings_generator import EmbeddingsGenerator
from qdrant_uploader import QdrantUploader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    parser = argparse.ArgumentParser(
        description='Process JSON documents and upload to Qdrant with embeddings'
    )
    parser.add_argument(
        'json_file',
        help='Path to the JSON file containing documents'
    )
    parser.add_argument(
        '--force-recreate',
        action='store_true',
        help='Force recreate the Qdrant collection (deletes existing data)'
    )
    parser.add_argument(
        '--batch-size',
        type=int,
        default=100,
        help='Batch size for processing (default: 100)'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Process documents but don\'t upload to Qdrant'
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

        if args.dry_run:
            logger.info("🏃 Dry run mode - skipping Qdrant upload")
            logger.info(f"Would have uploaded {len(chunks_with_embeddings)} documents")
            return

        # Step 3: Upload to Qdrant
        logger.info("🚀 Step 3: Uploading to Qdrant...")
        uploader = QdrantUploader()

        # Get embedding dimension and create collection
        embedding_dimension = len(chunks_with_embeddings[0]['embedding'])
        uploader.create_collection(
            vector_dimension=embedding_dimension,
            force_recreate=args.force_recreate
        )

        # Upload documents
        start_time = time.time()
        uploader.upload_documents(chunks_with_embeddings, batch_size=args.batch_size)
        upload_time = time.time() - start_time

        logger.info(f"✓ Uploaded documents in {upload_time:.2f} seconds")

        # Show collection info
        collection_info = uploader.get_collection_info()
        logger.info("📊 Collection Information:")
        logger.info(f"  - Name: {collection_info['name']}")
        logger.info(f"  - Status: {collection_info['status']}")
        logger.info(f"  - Points: {collection_info['points_count']}")
        logger.info(f"  - Vectors: {collection_info['vectors_count']}")

        logger.info("🎉 Process completed successfully!")

    except KeyboardInterrupt:
        logger.info("❌ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()