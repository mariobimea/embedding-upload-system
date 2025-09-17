#!/usr/bin/env python3
"""
Script to upload previously saved embeddings to Qdrant.
"""
import argparse
import sys
import logging
import time
import pickle
from pathlib import Path

from config import Config
from qdrant_uploader import QdrantUploader

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def load_embeddings(pickle_file):
    """Load embeddings from pickle file."""
    pickle_path = Path(pickle_file)

    if not pickle_path.exists():
        raise FileNotFoundError(f"Embeddings file not found: {pickle_path}")

    logger.info(f"📂 Loading embeddings from: {pickle_path}")

    with open(pickle_path, 'rb') as f:
        chunks_with_embeddings = pickle.load(f)

    logger.info(f"✓ Loaded {len(chunks_with_embeddings)} chunks with embeddings")

    # Validate data structure
    if not chunks_with_embeddings or not isinstance(chunks_with_embeddings[0], dict):
        raise ValueError("Invalid embeddings file format")

    required_keys = {'id', 'text', 'metadata', 'embedding'}
    if not all(key in chunks_with_embeddings[0] for key in required_keys):
        raise ValueError(f"Missing required keys in embeddings. Expected: {required_keys}")

    return chunks_with_embeddings


def main():
    parser = argparse.ArgumentParser(
        description='Upload previously saved embeddings to Qdrant'
    )
    parser.add_argument(
        'embeddings_file',
        help='Path to the pickle file containing embeddings (.pkl)'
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
        help='Batch size for uploading (default: 100)'
    )
    parser.add_argument(
        '--id-offset',
        type=int,
        default=0,
        help='Offset to add to all IDs to avoid conflicts (default: 0)'
    )

    args = parser.parse_args()

    try:
        # Validate configuration
        logger.info("🔧 Validating configuration...")
        Config.validate()

        # Load embeddings
        chunks_with_embeddings = load_embeddings(args.embeddings_file)

        # Apply ID offset if specified
        if args.id_offset > 0:
            logger.info(f"🔢 Applying ID offset: +{args.id_offset}")
            for chunk in chunks_with_embeddings:
                chunk['id'] = chunk['id'] + args.id_offset

        # Show info
        embedding_dimension = len(chunks_with_embeddings[0]['embedding'])
        logger.info(f"📊 Embeddings Info:")
        logger.info(f"  - Total chunks: {len(chunks_with_embeddings)}")
        logger.info(f"  - Embedding dimension: {embedding_dimension}")
        if args.id_offset > 0:
            logger.info(f"  - ID range: {min(chunk['id'] for chunk in chunks_with_embeddings)} to {max(chunk['id'] for chunk in chunks_with_embeddings)}")

        # Upload to Qdrant
        logger.info("🚀 Uploading to Qdrant...")
        uploader = QdrantUploader()

        # Create collection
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
        logger.info("📊 Final Collection Information:")
        logger.info(f"  - Name: {collection_info['name']}")
        logger.info(f"  - Status: {collection_info['status']}")
        logger.info(f"  - Points: {collection_info['points_count']}")
        logger.info(f"  - Vectors: {collection_info['vectors_count']}")

        logger.info("🎉 Upload completed successfully!")

    except KeyboardInterrupt:
        logger.info("❌ Process interrupted by user")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()