"""
Embedding System
Local embeddings using HuggingFace models
"""

import logging
from typing import List
from sentence_transformers import SentenceTransformer
import numpy as np

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class LocalEmbeddings:
    """Local embedding model wrapper"""
    
    # Available models (sorted by size/speed)
    AVAILABLE_MODELS = {
        'bge-small': {
            'name': 'BAAI/bge-small-en-v1.5',
            'dim': 384,
            'description': 'Fast, lightweight (33MB)',
            'speed': 'Very Fast'
        },
        'bge-base': {
            'name': 'BAAI/bge-base-en-v1.5',
            'dim': 768,
            'description': 'Balanced quality (109MB)',
            'speed': 'Fast'
        },
        'all-minilm': {
            'name': 'sentence-transformers/all-MiniLM-L6-v2',
            'dim': 384,
            'description': 'Popular, fast (80MB)',
            'speed': 'Very Fast'
        },
        'all-mpnet': {
            'name': 'sentence-transformers/all-mpnet-base-v2',
            'dim': 768,
            'description': 'High quality (420MB)',
            'speed': 'Medium'
        }
    }
    
    def __init__(self, model_name='bge-small'):
        """
        Initialize embedding model
        
        Args:
            model_name: Model identifier from AVAILABLE_MODELS
        """
        if model_name not in self.AVAILABLE_MODELS:
            logger.warning(f"Model {model_name} not found. Using 'bge-small'")
            model_name = 'bge-small'
        
        self.model_name = model_name
        self.model_info = self.AVAILABLE_MODELS[model_name]
        
        logger.info(f"Loading embedding model: {self.model_info['name']}")
        logger.info(f"Description: {self.model_info['description']}")
        
        try:
            self.model = SentenceTransformer(self.model_info['name'])
            self.embedding_dimension = self.model_info['dim']
            logger.info(f"✓ Model loaded successfully (dim: {self.embedding_dimension})")
        except Exception as e:
            logger.error(f"Error loading model: {str(e)}")
            raise
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """
        Embed a list of documents
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embeddings
        """
        try:
            logger.info(f"Embedding {len(texts)} documents...")
            embeddings = self.model.encode(
                texts,
                show_progress_bar=len(texts) > 10,
                convert_to_numpy=True
            )
            logger.info(f"✓ Embedded {len(texts)} documents")
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error embedding documents: {str(e)}")
            raise
    
    def embed_query(self, text: str) -> List[float]:
        """
        Embed a single query
        
        Args:
            text: Query text
            
        Returns:
            Embedding vector
        """
        try:
            embedding = self.model.encode(text, convert_to_numpy=True)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error embedding query: {str(e)}")
            raise
    
    def get_model_info(self) -> dict:
        """Get information about current model"""
        return {
            'model_key': self.model_name,
            'model_name': self.model_info['name'],
            'dimension': self.embedding_dimension,
            'description': self.model_info['description'],
            'speed': self.model_info['speed']
        }


class LangChainEmbeddingWrapper:
    """Wrapper to make LocalEmbeddings compatible with LangChain"""
    
    def __init__(self, local_embeddings: LocalEmbeddings):
        self.embeddings = local_embeddings
    
    def embed_documents(self, texts: List[str]) -> List[List[float]]:
        """Embed documents"""
        return self.embeddings.embed_documents(texts)
    
    def embed_query(self, text: str) -> List[float]:
        """Embed query"""
        return self.embeddings.embed_query(text)


def test_embeddings():
    """Test embedding functionality"""
    print("Testing Embedding System")
    print("=" * 60)
    
    # Test with bge-small (fastest)
    embeddings = LocalEmbeddings('bge-small')
    
    # Test documents
    docs = [
        "The cat sat on the mat",
        "Dogs are loyal animals",
        "Python is a programming language"
    ]
    
    print(f"\nEmbedding {len(docs)} documents...")
    doc_embeddings = embeddings.embed_documents(docs)
    print(f"✓ Document embeddings shape: {len(doc_embeddings)} x {len(doc_embeddings[0])}")
    
    # Test query
    query = "What is Python?"
    print(f"\nEmbedding query: '{query}'")
    query_embedding = embeddings.embed_query(query)
    print(f"✓ Query embedding shape: {len(query_embedding)}")
    
    # Calculate similarity
    from numpy import dot
    from numpy.linalg import norm
    
    def cosine_similarity(a, b):
        return dot(a, b) / (norm(a) * norm(b))
    
    print("\nSimilarity scores:")
    for i, doc in enumerate(docs):
        sim = cosine_similarity(query_embedding, doc_embeddings[i])
        print(f"  '{doc[:40]}...': {sim:.4f}")
    
    print("\n✓ Embedding system working correctly!")


if __name__ == "__main__":
    test_embeddings()

