"""
RAG Engine
Retrieval Augmented Generation using local Gemma + FAISS
"""

import logging
from typing import Dict, List
from langchain_community.llms import Ollama
from langchain.prompts import PromptTemplate
from langchain.chains import LLMChain

from vector_store import VectorStoreManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGEngine:
    """RAG system combining retrieval and generation"""
    
    def __init__(
        self,
        vector_store_manager: VectorStoreManager,
        model="gemma3:4b",
        ollama_url="http://localhost:11434"
    ):
        """
        Initialize RAG engine
        
        Args:
            vector_store_manager: Vector store for retrieval
            model: Ollama model name
            ollama_url: Ollama server URL
        """
        self.vector_store = vector_store_manager
        self.model = model
        
        # Initialize Gemma LLM
        logger.info(f"Initializing Gemma model: {model}")
        self.llm = Ollama(
            model=model,
            base_url=ollama_url,
            temperature=0.3  # Lower for more focused answers
        )
        
        # Create RAG prompt template
        self.prompt_template = self._create_rag_prompt()
    
    def _create_rag_prompt(self) -> PromptTemplate:
        """Create prompt template for RAG"""
        template = """You are a helpful AI assistant that answers questions based on the provided context.

Context from documents:
{context}

Question: {question}

Instructions:
- Answer the question using ONLY the information from the context above
- If the context doesn't contain enough information to answer, say "I don't have enough information in the documents to answer that question."
- Be specific and cite relevant details from the context
- Keep your answer clear and concise
- Do not make up information or use knowledge outside the provided context

Answer:"""
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def query(
        self,
        question: str,
        k: int = 4,
        max_context_chars: int = 3000,
        return_sources: bool = True,
        session_id: str = None
    ) -> Dict:
        """
        Query the RAG system (session-scoped)
        
        Args:
            question: User question
            k: Number of chunks to retrieve
            max_context_chars: Maximum context length
            return_sources: Whether to return source documents
            session_id: Session ID to filter results (for session isolation)
            
        Returns:
            Dict with answer and metadata
        """
        try:
            logger.info(f"Processing query: '{question[:100]}...' (session: {session_id})")
            
            # Step 1: Retrieve relevant context (session-scoped)
            context, sources = self.vector_store.get_relevant_context(
                question,
                k=k,
                max_chars=max_context_chars,
                session_id=session_id
            )
            
            if not context:
                return {
                    'success': True,
                    'answer': "I don't have any documents to answer your question. Please upload some documents first.",
                    'sources': [],
                    'context_used': ''
                }
            
            logger.info(f"Retrieved context: {len(context)} chars from {len(sources)} chunks")
            
            # Step 2: Generate answer with Gemma
            logger.info("Generating answer with Gemma...")
            
            prompt = self.prompt_template.format(
                context=context,
                question=question
            )
            
            answer = self.llm.invoke(prompt)
            
            logger.info(f"✓ Generated answer: {len(answer)} chars")
            
            # Build response
            response = {
                'success': True,
                'answer': answer.strip(),
                'question': question,
                'num_sources': len(sources),
                'context_length': len(context)
            }
            
            if return_sources:
                response['sources'] = sources
                response['context_used'] = context
            
            return response
        
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'answer': f"An error occurred: {str(e)}"
            }
    
    def chat(
        self,
        question: str,
        conversation_history: List[Dict] = None,
        k: int = 4
    ) -> Dict:
        """
        Chat with conversational context
        
        Args:
            question: User question
            conversation_history: Previous Q&A pairs
            k: Number of chunks to retrieve
            
        Returns:
            Dict with answer and metadata
        """
        # For now, treat each question independently
        # Could be enhanced with conversation memory
        return self.query(question, k=k)
    
    def get_model_info(self) -> Dict:
        """Get information about the RAG system"""
        return {
            'llm_model': self.model,
            'vector_store': self.vector_store.get_stats(),
            'embedding_model': self.vector_store.embeddings_model.get_model_info()
        }


class ConversationalRAG:
    """RAG with conversation history support"""
    
    def __init__(self, rag_engine: RAGEngine, max_history: int = 5):
        """
        Initialize conversational RAG
        
        Args:
            rag_engine: Base RAG engine
            max_history: Maximum conversation history to keep
        """
        self.rag_engine = rag_engine
        self.max_history = max_history
        self.conversation_history = []
    
    def chat(self, question: str, k: int = 4) -> Dict:
        """
        Chat with memory
        
        Args:
            question: User question
            k: Number of chunks to retrieve
            
        Returns:
            Dict with answer and metadata
        """
        # Get answer
        result = self.rag_engine.query(question, k=k)
        
        if result['success']:
            # Add to history
            self.conversation_history.append({
                'question': question,
                'answer': result['answer']
            })
            
            # Trim history
            if len(self.conversation_history) > self.max_history:
                self.conversation_history = self.conversation_history[-self.max_history:]
            
            result['conversation_length'] = len(self.conversation_history)
        
        return result
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        logger.info("Cleared conversation history")
    
    def get_history(self) -> List[Dict]:
        """Get conversation history"""
        return self.conversation_history


if __name__ == "__main__":
    # Test RAG engine
    print("Testing RAG Engine")
    print("=" * 60)
    
    # Create vector store and RAG engine
    from document_processor import DocumentProcessor
    
    vector_store = VectorStoreManager(
        store_path="test_vector_store",
        embedding_model='bge-small'
    )
    
    rag_engine = RAGEngine(vector_store)
    
    print("\n✓ RAG Engine initialized")
    print(f"Model info: {rag_engine.get_model_info()}")
    
    # Test query (assumes vector store has documents)
    if vector_store.vector_store.index.ntotal > 0:
        question = "What is Python?"
        print(f"\nQuerying: {question}")
        
        result = rag_engine.query(question, k=2)
        
        if result['success']:
            print(f"\nAnswer: {result['answer']}")
            print(f"Used {result['num_sources']} sources")
        else:
            print(f"Error: {result.get('error')}")
    else:
        print("\n⚠️  No documents in vector store. Upload documents first.")

