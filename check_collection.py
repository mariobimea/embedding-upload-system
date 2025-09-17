#!/usr/bin/env python3
"""
Quick script to check the current state of the Qdrant collection.
"""
from config import Config
from qdrant_uploader import QdrantUploader

def check_collection_status():
    """Check the current status of the consultasv collection."""
    print(f"🔍 Checking collection: {Config.QDRANT_COLLECTION_NAME}")

    try:
        uploader = QdrantUploader()

        # Get collection info
        collection_info = uploader.get_collection_info()

        print("📊 Collection Status:")
        print(f"  - Name: {collection_info['name']}")
        print(f"  - Status: {collection_info['status']}")
        print(f"  - Total Points: {collection_info['points_count']}")
        print(f"  - Vectors Count: {collection_info['vectors_count']}")
        print(f"  - Indexed Vectors: {collection_info['indexed_vectors_count']}")

        if collection_info['points_count'] > 0:
            print(f"✅ Collection has {collection_info['points_count']} chunks uploaded!")
        else:
            print("⏳ No chunks uploaded yet - processes are still generating embeddings")

    except Exception as e:
        print(f"❌ Error checking collection: {e}")

if __name__ == '__main__':
    Config.validate()
    check_collection_status()