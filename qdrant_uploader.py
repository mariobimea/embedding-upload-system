"""
Qdrant uploader - Manages collection creation and document upload to Qdrant.
"""
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import List, Dict, Any, Optional
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QdrantUploader:
    def __init__(self, url: str = None, api_key: str = None, collection_name: str = None):
        self.url = url or Config.QDRANT_URL
        self.api_key = api_key or Config.QDRANT_API_KEY
        self.collection_name = collection_name or Config.QDRANT_COLLECTION_NAME

        # Initialize Qdrant client
        self.client = QdrantClient(
            url=self.url,
            api_key=self.api_key if self.api_key else None
        )

        logger.info(f"Connected to Qdrant at {self.url}")

    def create_collection(self, vector_dimension: int, force_recreate: bool = False):
        """
        Create collection in Qdrant with the specified vector dimension.

        Args:
            vector_dimension: Dimension of the embedding vectors
            force_recreate: If True, delete existing collection and recreate
        """
        try:
            # Check if collection exists
            collections = self.client.get_collections().collections
            collection_exists = any(col.name == self.collection_name for col in collections)

            if collection_exists:
                if force_recreate:
                    logger.info(f"Deleting existing collection: {self.collection_name}")
                    self.client.delete_collection(self.collection_name)
                else:
                    logger.info(f"Collection {self.collection_name} already exists")
                    return

            # Create collection
            logger.info(f"Creating collection: {self.collection_name} with dimension {vector_dimension}")
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=VectorParams(
                    size=vector_dimension,
                    distance=Distance.COSINE
                )
            )
            logger.info(f"✓ Collection {self.collection_name} created successfully")

        except Exception as e:
            logger.error(f"Error creating collection: {e}")
            raise

    def upload_documents(self, documents: List[Dict[str, Any]], batch_size: int = 100):
        """
        Upload documents with embeddings to Qdrant.

        Args:
            documents: List of documents with 'id', 'text', 'metadata', and 'embedding'
            batch_size: Number of documents to upload in each batch
        """
        total_docs = len(documents)
        logger.info(f"Uploading {total_docs} documents to collection {self.collection_name}")

        for i in range(0, total_docs, batch_size):
            batch = documents[i:i + batch_size]
            points = []

            for doc in batch:
                point = PointStruct(
                    id=doc['id'],
                    vector=doc['embedding'],
                    payload={
                        'text': doc['text'],
                        **doc['metadata']
                    }
                )
                points.append(point)

            try:
                # Upload batch
                self.client.upsert(
                    collection_name=self.collection_name,
                    points=points
                )
                logger.info(f"Uploaded batch {i//batch_size + 1}/{(total_docs + batch_size - 1)//batch_size}")

            except Exception as e:
                logger.error(f"Error uploading batch {i//batch_size + 1}: {e}")
                raise

        logger.info(f"✓ Successfully uploaded {total_docs} documents")

    def search_similar(self, query_vector: List[float], limit: int = 10) -> List[Dict]:
        """Search for similar documents using a query vector."""
        try:
            results = self.client.search(
                collection_name=self.collection_name,
                query_vector=query_vector,
                limit=limit
            )

            return [
                {
                    'id': hit.id,
                    'score': hit.score,
                    'payload': hit.payload
                }
                for hit in results
            ]

        except Exception as e:
            logger.error(f"Error searching: {e}")
            raise

    def get_collection_info(self) -> Dict:
        """Get information about the collection."""
        try:
            info = self.client.get_collection(self.collection_name)
            return {
                'name': self.collection_name,
                'status': info.status,
                'vectors_count': info.vectors_count,
                'indexed_vectors_count': info.indexed_vectors_count,
                'points_count': info.points_count
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {e}")
            raise

    def delete_collection(self):
        """Delete the collection."""
        try:
            self.client.delete_collection(self.collection_name)
            logger.info(f"✓ Collection {self.collection_name} deleted")
        except Exception as e:
            logger.error(f"Error deleting collection: {e}")
            raise