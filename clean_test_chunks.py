#!/usr/bin/env python3
"""
Script to remove the 85 test chunks from the consultasv collection.
"""
from config import Config
from qdrant_uploader import QdrantUploader

def clean_test_chunks():
    """Remove the test chunks from the collection."""
    print(f"🧹 Cleaning test chunks from collection: {Config.QDRANT_COLLECTION_NAME}")

    try:
        uploader = QdrantUploader()

        # Get current collection info
        collection_info = uploader.get_collection_info()
        print(f"📊 Current state: {collection_info['points_count']} chunks")

        if collection_info['points_count'] == 85:
            print("🎯 Found exactly 85 test chunks - proceeding to delete collection and recreate")

            # Delete the entire collection to remove test data
            uploader.delete_collection()
            print("✅ Test collection deleted")

            # The main processes will recreate it when they start uploading
            print("✅ Collection will be recreated automatically when main processes start uploading")

        elif collection_info['points_count'] > 85:
            print(f"⚠️  Collection has {collection_info['points_count']} chunks (more than test data)")
            print("❌ Cannot safely clean - main upload may have started")

        else:
            print(f"❓ Collection has {collection_info['points_count']} chunks (unexpected)")

    except Exception as e:
        print(f"❌ Error cleaning collection: {e}")

if __name__ == '__main__':
    Config.validate()
    clean_test_chunks()