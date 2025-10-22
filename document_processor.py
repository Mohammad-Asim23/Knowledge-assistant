"""
Document Processor
Handles document loading, parsing, and chunking for RAG system
"""

import os
import logging
from typing import List, Dict
from pathlib import Path

# Document loaders
from langchain_community.document_loaders import (
    PyPDFLoader,
    TextLoader,
    CSVLoader
)
# For DOCX files
try:
    from langchain_community.document_loaders import Docx2txtLoader
    DOCX_AVAILABLE = True
except ImportError:
    try:
        from langchain_community.document_loaders import UnstructuredWordDocumentLoader
        DOCX_AVAILABLE = True
    except ImportError:
        DOCX_AVAILABLE = False

# Enhanced PDF support
try:
    import pdfplumber
    PDFPLUMBER_AVAILABLE = True
except ImportError:
    PDFPLUMBER_AVAILABLE = False

try:
    from PyPDF2 import PdfReader
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

# OCR support (optional)
try:
    from pdf2image import convert_from_path
    import pytesseract
    from PIL import Image
    OCR_AVAILABLE = True
except ImportError:
    OCR_AVAILABLE = False

from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Process and chunk documents for RAG"""
    
    SUPPORTED_EXTENSIONS = {
        '.pdf': 'PDF Document',
        '.txt': 'Text File',
        '.docx': 'Word Document',
        '.doc': 'Word Document',
        '.csv': 'CSV File',
        '.md': 'Markdown File'
    }
    
    def __init__(self, chunk_size=1000, chunk_overlap=200):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of text chunks
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""],
            keep_separator=False
        )
    
    def extract_pdf_text(self, file_path: str) -> str:
        """
        Extract text from PDF with multiple fallback methods
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            Extracted text
        """
        text = ""
        
        # Method 1: Try pdfplumber (best for complex PDFs)
        if PDFPLUMBER_AVAILABLE:
            try:
                logger.info(f"Trying pdfplumber for {file_path}")
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                
                if text.strip():
                    logger.info(f"✓ Extracted {len(text)} characters with pdfplumber")
                    return text
            except Exception as e:
                logger.warning(f"pdfplumber failed: {str(e)}")
        
        # Method 2: Try PyPDF2 (good for standard PDFs)
        if PYPDF2_AVAILABLE:
            try:
                logger.info(f"Trying PyPDF2 for {file_path}")
                reader = PdfReader(file_path)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
                
                if text.strip():
                    logger.info(f"✓ Extracted {len(text)} characters with PyPDF2")
                    return text
            except Exception as e:
                logger.warning(f"PyPDF2 failed: {str(e)}")
        
        # Method 3: Try PyPDFLoader (LangChain default)
        try:
            logger.info(f"Trying PyPDFLoader for {file_path}")
            loader = PyPDFLoader(file_path)
            docs = loader.load()
            text = "\n".join([doc.page_content for doc in docs])
            
            if text.strip():
                logger.info(f"✓ Extracted {len(text)} characters with PyPDFLoader")
                return text
        except Exception as e:
            logger.warning(f"PyPDFLoader failed: {str(e)}")
        
        # Method 4: Try OCR (for scanned PDFs)
        if OCR_AVAILABLE and not text.strip():
            try:
                logger.info(f"Trying OCR for {file_path} (scanned PDF?)")
                images = convert_from_path(file_path)
                
                for i, image in enumerate(images):
                    logger.info(f"OCR processing page {i+1}/{len(images)}")
                    page_text = pytesseract.image_to_string(image)
                    text += page_text + "\n"
                
                if text.strip():
                    logger.info(f"✓ Extracted {len(text)} characters with OCR")
                    return text
            except Exception as e:
                logger.warning(f"OCR failed: {str(e)}")
        
        # If all methods fail
        if not text.strip():
            error_msg = "Could not extract text from PDF. "
            if not PDFPLUMBER_AVAILABLE and not PYPDF2_AVAILABLE:
                error_msg += "Install enhanced PDF support: pip install pdfplumber PyPDF2"
            elif not OCR_AVAILABLE:
                error_msg += "PDF may be scanned. Install OCR: pip install pdf2image pytesseract poppler-utils"
            else:
                error_msg += "PDF may be encrypted, corrupted, or image-only without text."
            
            raise ValueError(error_msg)
        
        return text

    def load_document(self, file_path: str) -> List[Document]:
        """
        Load document based on file type
        
        Args:
            file_path: Path to document
            
        Returns:
            List of Document objects
        """
        file_ext = Path(file_path).suffix.lower()
        
        try:
            if file_ext == '.pdf':
                # Use enhanced PDF extraction
                text = self.extract_pdf_text(file_path)
                
                # Create document with extracted text
                doc = Document(
                    page_content=text,
                    metadata={
                        'source': os.path.basename(file_path),
                        'file_path': file_path,
                        'file_type': file_ext
                    }
                )
                return [doc]
            elif file_ext == '.txt':
                loader = TextLoader(file_path, encoding='utf-8')
            elif file_ext in ['.docx', '.doc']:
                if not DOCX_AVAILABLE:
                    raise ValueError("DOCX support not available. Install: pip install docx2txt")
                try:
                    loader = Docx2txtLoader(file_path)
                except:
                    loader = UnstructuredWordDocumentLoader(file_path)
            elif file_ext == '.csv':
                loader = CSVLoader(file_path)
            elif file_ext == '.md':
                loader = TextLoader(file_path, encoding='utf-8')
            else:
                raise ValueError(f"Unsupported file type: {file_ext}")
            
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} document(s) from {file_path}")
            
            # Add metadata
            for doc in documents:
                doc.metadata['source'] = os.path.basename(file_path)
                doc.metadata['file_path'] = file_path
                doc.metadata['file_type'] = file_ext
            
            return documents
        
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {str(e)}")
            raise
    
    def chunk_documents(self, documents: List[Document]) -> List[Document]:
        """
        Split documents into chunks
        
        Args:
            documents: List of Document objects
            
        Returns:
            List of chunked Document objects
        """
        try:
            chunks = self.text_splitter.split_documents(documents)
            
            # Add chunk metadata
            for i, chunk in enumerate(chunks):
                chunk.metadata['chunk_id'] = i
                chunk.metadata['chunk_size'] = len(chunk.page_content)
            
            logger.info(f"Created {len(chunks)} chunks from {len(documents)} documents")
            return chunks
        
        except Exception as e:
            logger.error(f"Error chunking documents: {str(e)}")
            raise
    
    def process_document(self, file_path: str) -> Dict:
        """
        Complete document processing pipeline
        
        Args:
            file_path: Path to document
            
        Returns:
            Dict with processing results
        """
        try:
            # Load document
            documents = self.load_document(file_path)
            
            # Check if documents have content
            total_chars = sum(len(doc.page_content) for doc in documents)
            if total_chars == 0:
                return {
                    'success': False,
                    'error': 'Document appears to be empty or unreadable. No text content found.'
                }
            
            # Chunk documents
            chunks = self.chunk_documents(documents)
            
            # Validate chunks
            if not chunks or len(chunks) == 0:
                return {
                    'success': False,
                    'error': f'Document loaded but no text chunks could be created. Document may be too short or empty. Total characters: {total_chars}'
                }
            
            return {
                'success': True,
                'file_name': os.path.basename(file_path),
                'file_type': Path(file_path).suffix,
                'num_documents': len(documents),
                'num_chunks': len(chunks),
                'total_characters': total_chars,
                'chunks': chunks
            }
        
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    @staticmethod
    def is_supported_file(filename: str) -> bool:
        """Check if file type is supported"""
        ext = Path(filename).suffix.lower()
        return ext in DocumentProcessor.SUPPORTED_EXTENSIONS
    
    @staticmethod
    def get_file_info(file_path: str) -> Dict:
        """Get file information"""
        file_path = Path(file_path)
        return {
            'name': file_path.name,
            'size': file_path.stat().st_size,
            'extension': file_path.suffix,
            'type': DocumentProcessor.SUPPORTED_EXTENSIONS.get(
                file_path.suffix.lower(), 
                'Unknown'
            )
        }


if __name__ == "__main__":
    # Test the processor
    processor = DocumentProcessor()
    
    print("Document Processor Ready")
    print("=" * 50)
    print(f"Supported file types:")
    for ext, desc in DocumentProcessor.SUPPORTED_EXTENSIONS.items():
        print(f"  {ext:8} - {desc}")

