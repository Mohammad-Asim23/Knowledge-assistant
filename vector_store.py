"""
Vector Store Manager
FAISS-based vector storage and retrieval
"""

import os
import json
import pickle
import logging
from typing import List, Dict, Tuple
from pathlib import Path

import faiss
import numpy as np
from langchain.schema import Document
from langchain_community.vectorstores import FAISS
from langchain_community.docstore.in_memory import InMemoryDocstore

from embeddings import LocalEmbeddings, LangChainEmbeddingWrapper

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class VectorStoreManager:
    """Manage FAISS vector store for document retrieval"""
    
    def __init__(self, store_path="vector_store", embedding_model='bge-small'):
        """
        Initialize vector store manager
        
        Args:
            store_path: Path to store vector database
            embedding_model: Embedding model to use
        """
        self.store_path = Path(store_path)
        self.store_path.mkdir(parents=True, exist_ok=True)
        
        # Initialize embeddings
        self.embeddings_model = LocalEmbeddings(embedding_model)
        self.embeddings = LangChainEmbeddingWrapper(self.embeddings_model)
        
        # Initialize or load vector store
        self.vector_store = None
        self.metadata_file = self.store_path / "metadata.json"
        self.documents_file = self.store_path / "documents.pkl"
        
        self._load_or_create_store()
    
    def _load_or_create_store(self):
        """Load existing store or create new one"""
        faiss_index_path = self.store_path / "index.faiss"
        
        if faiss_index_path.exists() and self.documents_file.exists():
            logger.info("Loading existing vector store...")
            try:
                self.vector_store = FAISS.load_local(
                    str(self.store_path),
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
                logger.info(f"✓ Loaded vector store with {self.vector_store.index.ntotal} vectors")
            except Exception as e:
                logger.error(f"Error loading vector store: {str(e)}")
                self._create_new_store()
        else:
            self._create_new_store()
    
    def _create_new_store(self):
        """Create a new empty vector store"""
        logger.info("Creating new vector store...")
        
        # Create empty FAISS index
        dimension = self.embeddings_model.embedding_dimension
        index = faiss.IndexFlatL2(dimension)
        
        # Create empty docstore
        docstore = InMemoryDocstore({})
        index_to_docstore_id = {}
        
        # Create FAISS vector store
        self.vector_store = FAISS(
            embedding_function=self.embeddings.embed_query,
            index=index,
            docstore=docstore,
            index_to_docstore_id=index_to_docstore_id
        )
        
        logger.info("✓ Created new vector store")
    
    def add_documents(self, documents: List[Document], session_id: str = None) -> Dict:
        """
        Add documents to vector store with session tracking
        
        Args:
            documents: List of Document objects with chunks
            session_id: Session identifier to associate documents with
            
        Returns:
            Dict with addition results
        """
        try:
            if not documents:
                return {'success': False, 'error': 'No documents provided'}
            
            # Add session_id to document metadata
            if session_id:
                for doc in documents:
                    doc.metadata['session_id'] = session_id
            
            logger.info(f"Adding {len(documents)} documents to vector store (session: {session_id})...")
            
            # Add to vector store
            ids = self.vector_store.add_documents(documents)
            
            # Save the updated store
            self._save_store()
            
            logger.info(f"✓ Added {len(documents)} documents to session {session_id}")
            
            return {
                'success': True,
                'num_added': len(documents),
                'total_vectors': self.vector_store.index.ntotal,
                'ids': ids,
                'session_id': session_id
            }
        
        except Exception as e:
            logger.error(f"Error adding documents: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def similarity_search(
        self, 
        query: str, 
        k: int = 4,
        score_threshold: float = None,
        session_id: str = None
    ) -> List[Tuple[Document, float]]:
        """
        Search for similar documents (optionally filtered by session)
        
        Args:
            query: Query string
            k: Number of results to return
            score_threshold: Minimum similarity score (optional)
            session_id: Filter by session ID (optional)
            
        Returns:
            List of (Document, score) tuples
        """
        try:
            if self.vector_store.index.ntotal == 0:
                logger.warning("Vector store is empty")
                return []
            
            logger.info(f"Searching for: '{query[:50]}...' (k={k}, session={session_id})")
            
            # Perform similarity search with scores (get more results for filtering)
            search_k = k * 3 if session_id else k  # Get more to filter by session
            results = self.vector_store.similarity_search_with_score(query, k=search_k)
            
            # Filter by session_id if provided
            if session_id:
                results = [
                    (doc, score) for doc, score in results 
                    if doc.metadata.get('session_id') == session_id
                ]
                # Limit to k results after filtering
                results = results[:k]
            
            # Filter by score threshold if provided
            if score_threshold is not None:
                results = [(doc, score) for doc, score in results if score >= score_threshold]
            
            logger.info(f"✓ Found {len(results)} relevant documents")
            
            return results
        
        except Exception as e:
            logger.error(f"Error during search: {str(e)}")
            return []
    
    def get_relevant_context(
        self, 
        query: str, 
        k: int = 4,
        max_chars: int = 3000,
        session_id: str = None
    ) -> Tuple[str, List[Dict]]:
        """
        Get relevant context for a query (optionally filtered by session)
        
        Args:
            query: Query string
            k: Number of chunks to retrieve
            max_chars: Maximum characters in context
            session_id: Filter by session ID (optional)
            
        Returns:
            Tuple of (context_string, source_documents)
        """
        results = self.similarity_search(query, k=k, session_id=session_id)
        
        if not results:
            return "", []
        
        # Build context
        context_parts = []
        sources = []
        total_chars = 0
        
        for doc, score in results:
            chunk_text = doc.page_content
            chunk_len = len(chunk_text)
            
            # Check if we're within character limit
            if total_chars + chunk_len > max_chars:
                remaining = max_chars - total_chars
                if remaining > 100:  # Only add if meaningful
                    chunk_text = chunk_text[:remaining] + "..."
                    context_parts.append(chunk_text)
                break
            
            context_parts.append(chunk_text)
            total_chars += chunk_len
            
            # Add source info
            sources.append({
                'source': doc.metadata.get('source', 'Unknown'),
                'chunk_id': doc.metadata.get('chunk_id', 0),
                'score': float(score),
                'text_preview': chunk_text[:200] + "..." if len(chunk_text) > 200 else chunk_text
            })
        
        context = "\n\n".join(context_parts)
        
        logger.info(f"Built context: {len(context)} chars from {len(sources)} chunks")
        
        return context, sources
    
    def _save_store(self):
        """Save vector store to disk"""
        try:
            self.vector_store.save_local(str(self.store_path))
            logger.info(f"✓ Saved vector store to {self.store_path}")
        except Exception as e:
            logger.error(f"Error saving vector store: {str(e)}")
    
    def get_stats(self) -> Dict:
        """Get statistics about the vector store"""
        return {
            'total_vectors': self.vector_store.index.ntotal,
            'embedding_dimension': self.embeddings_model.embedding_dimension,
            'model': self.embeddings_model.get_model_info(),
            'store_path': str(self.store_path)
        }
    
    def clear_store(self):
        """Clear all vectors from the store"""
        logger.info("Clearing vector store...")
        self._create_new_store()
        self._save_store()
        logger.info("✓ Vector store cleared")
    
    def get_session_documents(self, session_id: str) -> List[str]:
        """
        Get list of unique document sources for a session
        
        Args:
            session_id: Session identifier
            
        Returns:
            List of document source names
        """
        try:
            if self.vector_store.index.ntotal == 0:
                return []
            
            # Get all documents from docstore
            sources = set()
            for doc_id in self.vector_store.docstore._dict:
                doc = self.vector_store.docstore._dict[doc_id]
                if doc.metadata.get('session_id') == session_id:
                    sources.add(doc.metadata.get('source', 'Unknown'))
            
            return list(sources)
        except Exception as e:
            logger.error(f"Error getting session documents: {str(e)}")
            return []
    
    def get_session_document_count(self, session_id: str) -> int:
        """
        Get count of document chunks for a session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Number of document chunks
        """
        try:
            if self.vector_store.index.ntotal == 0:
                return 0
            
            count = 0
            for doc_id in self.vector_store.docstore._dict:
                doc = self.vector_store.docstore._dict[doc_id]
                if doc.metadata.get('session_id') == session_id:
                    count += 1
            
            return count
        except Exception as e:
            logger.error(f"Error counting session documents: {str(e)}")
            return 0
    
    def clear_session_documents(self, session_id: str):
        """
        Clear all documents for a specific session
        
        Args:
            session_id: Session identifier
        """
        logger.info(f"Clearing documents for session {session_id}...")
        
        try:
            if self.vector_store.index.ntotal == 0:
                return
            
            # Collect documents to keep (not from this session)
            docs_to_keep = []
            for doc_id in self.vector_store.docstore._dict:
                doc = self.vector_store.docstore._dict[doc_id]
                if doc.metadata.get('session_id') != session_id:
                    docs_to_keep.append(doc)
            
            # Rebuild vector store with remaining documents
            if docs_to_keep:
                logger.info(f"Rebuilding store with {len(docs_to_keep)} documents...")
                self._create_new_store()
                self.vector_store.add_documents(docs_to_keep)
            else:
                # No documents left, clear store
                self._create_new_store()
            
            self._save_store()
            logger.info(f"✓ Cleared session {session_id} documents")
            
        except Exception as e:
            logger.error(f"Error clearing session documents: {str(e)}")
    
    def delete_by_source(self, source_name: str):
        """Delete all documents from a specific source"""
        # This is complex with FAISS, might need to rebuild the index
        # For now, we'll note this as a limitation
        logger.warning("Selective deletion not yet implemented for FAISS")
        raise NotImplementedError("Selective deletion requires rebuilding the index")


if __name__ == "__main__":
    # Test vector store
    print("Testing Vector Store")
    print("=" * 60)
    
    # Create manager
    manager = VectorStoreManager(store_path="test_vector_store")
    
    # Create test documents
    from langchain.schema import Document
    
    docs = [
        Document(
            page_content="Python is a high-level programming language.",
            metadata={'source': 'test1.txt', 'chunk_id': 0}
        ),
        Document(
            page_content="Machine learning is a subset of artificial intelligence.",
            metadata={'source': 'test2.txt', 'chunk_id': 0}
        ),
        Document(
            page_content="FAISS is a library for efficient similarity search.",
            metadata={'source': 'test3.txt', 'chunk_id': 0}
        )
    ]
    
    # Add documents
    result = manager.add_documents(docs)
    print(f"\n✓ Added documents: {result}")
    
    # Search
    query = "What is machine learning?"
    results = manager.similarity_search(query, k=2)
    print(f"\nSearch results for '{query}':")
    for doc, score in results:
        print(f"  - Score: {score:.4f}")
        print(f"    Text: {doc.page_content[:60]}...")
    
    # Get stats
    stats = manager.get_stats()
    print(f"\nStore stats: {stats}")

