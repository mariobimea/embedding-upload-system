import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'text-embedding-3-small')

    # Qdrant Configuration
    QDRANT_URL = os.getenv('QDRANT_URL', 'http://localhost:6333')
    QDRANT_API_KEY = os.getenv('QDRANT_API_KEY')
    QDRANT_COLLECTION_NAME = os.getenv('QDRANT_COLLECTION_NAME', 'documents')

    # Processing Configuration
    MAX_CHUNK_LENGTH = int(os.getenv('MAX_CHUNK_LENGTH', '1200'))

    @classmethod
    def validate(cls):
        """Validate that required environment variables are set."""
        if not cls.OPENAI_API_KEY:
            raise ValueError("OPENAI_API_KEY is required")

        print(f"✓ Configuration loaded:")
        print(f"  - Qdrant URL: {cls.QDRANT_URL}")
        print(f"  - Collection: {cls.QDRANT_COLLECTION_NAME}")
        print(f"  - Embedding model: {cls.EMBEDDING_MODEL}")
        print(f"  - Max chunk length: {cls.MAX_CHUNK_LENGTH}")