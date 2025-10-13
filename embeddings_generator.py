"""
Embeddings generator - Creates vector embeddings using OpenAI API.
"""
import openai
from typing import List, Dict, Any
import time
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EmbeddingsGenerator:
    def __init__(self, api_key: str = None, model: str = None):
        self.client = openai.OpenAI(
            api_key=api_key or Config.OPENAI_API_KEY
        )
        self.model = model or Config.EMBEDDING_MODEL

    def generate_embeddings(self, chunks: List[Dict[str, Any]], batch_size: int = 100) -> List[Dict[str, Any]]:
        """
        Generate embeddings for a list of text chunks.

        Args:
            chunks: List of chunks with 'id', 'text', and 'metadata'
            batch_size: Number of texts to process in each API call

        Returns:
            List of chunks with added 'embedding' field
        """
        results = []
        total_chunks = len(chunks)

        logger.info(f"Generating embeddings for {total_chunks} chunks using model {self.model}")

        for i in range(0, total_chunks, batch_size):
            batch = chunks[i:i + batch_size]
            batch_texts = [chunk['text'] for chunk in batch]

            logger.info(f"Processing batch {i//batch_size + 1}/{(total_chunks + batch_size - 1)//batch_size}")

            try:
                # Generate embeddings for the batch
                response = self.client.embeddings.create(
                    input=batch_texts,
                    model=self.model
                )

                # Add embeddings to chunks
                for j, chunk in enumerate(batch):
                    embedding_data = response.data[j]
                    chunk_with_embedding = chunk.copy()
                    chunk_with_embedding['embedding'] = embedding_data.embedding
                    results.append(chunk_with_embedding)

                # Small delay to avoid rate limiting
                time.sleep(0.1)

            except Exception as e:
                logger.error(f"Error generating embeddings for batch {i//batch_size + 1}: {e}")
                raise

        logger.info(f"Successfully generated embeddings for {len(results)} chunks")
        return results

    def generate_single_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        try:
            response = self.client.embeddings.create(
                input=[text],
                model=self.model
            )
            return response.data[0].embedding
        except Exception as e:
            logger.error(f"Error generating single embedding: {e}")
            raise

    def get_embedding_dimension(self) -> int:
        """Get the dimension of embeddings for the current model."""
        test_embedding = self.generate_single_embedding("test")
        return len(test_embedding)