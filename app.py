"""
Offline Knowledge Assistant - Enhanced RAG with Session Persistence
Privacy-first local knowledge base with conversation memory
"""

from flask import Flask, render_template, request, jsonify, session
import os
import secrets
import logging
from werkzeug.utils import secure_filename
from pathlib import Path

from document_processor import DocumentProcessor
from vector_store import VectorStoreManager
from rag_engine import RAGEngine
from session_manager import SessionManager

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB
app.config['UPLOAD_FOLDER'] = 'documents'
app.config['VECTOR_STORE_PATH'] = 'vector_store'
app.config['SESSIONS_PATH'] = 'sessions'

# Ensure directories exist
for folder in [app.config['UPLOAD_FOLDER'], app.config['VECTOR_STORE_PATH'], app.config['SESSIONS_PATH']]:
    os.makedirs(folder, exist_ok=True)

# Initialize components
document_processor = DocumentProcessor(chunk_size=500, chunk_overlap=100)
vector_store = VectorStoreManager(
    store_path=app.config['VECTOR_STORE_PATH'],
    embedding_model='bge-small'
)
rag_engine = RAGEngine(vector_store, model="gemma3:4b")
session_manager = SessionManager(sessions_dir=app.config['SESSIONS_PATH'])


def get_session_id():
    """Get or create session ID"""
    if 'session_id' not in session:
        session['session_id'] = secrets.token_hex(16)
    return session['session_id']


@app.route('/')
def index():
    """Render main interface"""
    return render_template('index.html')


@app.route('/api/upload', methods=['POST'])
def upload_document():
    """Upload and process document (ONE document per session)"""
    filepath = None
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not document_processor.is_supported_file(file.filename):
            return jsonify({
                'success': False,
                'error': f'Unsupported file type. Supported: {", ".join(DocumentProcessor.SUPPORTED_EXTENSIONS.keys())}'
            }), 400
        
        # Get current session ID
        session_id = get_session_id()
        
        # CHECK: Does this session already have a document?
        existing_docs = vector_store.get_session_documents(session_id)
        if len(existing_docs) > 0:
            return jsonify({
                'success': False,
                'error': f'This session already has a document: {existing_docs[0]}. Please create a new session to upload another document.',
                'has_document': True,
                'existing_document': existing_docs[0]
            }), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Process document
        result = document_processor.process_document(filepath)
        
        if not result['success']:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify(result), 400
        
        # Add to vector store with session_id
        chunks = result['chunks']
        add_result = vector_store.add_documents(chunks, session_id=session_id)
        
        if not add_result['success']:
            if os.path.exists(filepath):
                os.remove(filepath)
            return jsonify(add_result), 500
        
        return jsonify({
            'success': True,
            'message': f'Successfully processed {filename}',
            'file_name': result['file_name'],
            'num_chunks': result['num_chunks'],
            'total_characters': result['total_characters'],
            'vectors_added': add_result['num_added'],
            'total_vectors': add_result['total_vectors']
        })
    
    except Exception as e:
        if filepath and os.path.exists(filepath):
            try:
                os.remove(filepath)
            except:
                pass
        
        return jsonify({
            'success': False,
            'error': f'Upload failed: {str(e)}'
        }), 500


@app.route('/api/query', methods=['POST'])
def query():
    """Query with session persistence (session-scoped documents)"""
    try:
        data = request.get_json()
        question = data.get('question', '').strip()
        k = int(data.get('k', 4))
        
        if not question:
            return jsonify({'success': False, 'error': 'No question provided'}), 400
        
        session_id = get_session_id()
        
        # Query RAG system (filtered by current session)
        result = rag_engine.query(question, k=k, return_sources=True, session_id=session_id)
        
        if result['success']:
            # Save to session
            session_manager.save_conversation(
                session_id=session_id,
                question=question,
                answer=result['answer'],
                sources=result.get('sources', []),
                context_used=result.get('context_used', '')
            )
        
        return jsonify(result)
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Query failed: {str(e)}'
        }), 500


@app.route('/api/sessions', methods=['GET'])
def list_sessions():
    """List all sessions"""
    try:
        sessions = session_manager.list_sessions()
        return jsonify({
            'success': True,
            'sessions': sessions,
            'count': len(sessions)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sessions/<session_id>', methods=['GET'])
def get_session_history(session_id):
    """Get session conversation history"""
    try:
        history = session_manager.get_conversation_history(session_id)
        
        return jsonify({
            'success': True,
            'session_id': session_id,
            'history': history,
            'count': len(history)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sessions/<session_id>', methods=['DELETE'])
def delete_session(session_id):
    """Delete a session"""
    try:
        success = session_manager.delete_session(session_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': f'Deleted session {session_id}'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Session not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sessions/<session_id>/clear', methods=['POST'])
def clear_session(session_id):
    """Clear session conversation"""
    try:
        success = session_manager.clear_conversation(session_id)
        
        if success:
            return jsonify({
                'success': True,
                'message': 'Conversation cleared'
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Session not found'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/sessions/<session_id>/export', methods=['GET'])
def export_session(session_id):
    """Export session"""
    try:
        format = request.args.get('format', 'json')
        data = session_manager.export_session(session_id, format)
        
        if data:
            return jsonify({
                'success': True,
                'data': data,
                'format': format
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Session not found or export failed'
            }), 404
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/documents', methods=['GET'])
def list_documents():
    """List uploaded documents (session-scoped)"""
    try:
        session_id = get_session_id()
        
        # Get session documents from vector store
        session_docs = vector_store.get_session_documents(session_id)
        
        # Get file info for each document
        documents = []
        documents_path = Path(app.config['UPLOAD_FOLDER'])
        
        for doc_name in session_docs:
            file_path = documents_path / doc_name
            if file_path.exists():
                file_info = document_processor.get_file_info(str(file_path))
                documents.append(file_info)
        
        return jsonify({
            'success': True,
            'documents': documents,
            'count': len(documents),
            'session_id': session_id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/documents/<path:filename>', methods=['DELETE'])
def delete_document(filename):
    """Delete a specific document"""
    try:
        file_path = Path(app.config['UPLOAD_FOLDER']) / filename
        
        if not file_path.exists():
            return jsonify({
                'success': False,
                'error': 'Document not found'
            }), 404
        
        file_path.unlink()
        
        remaining_docs = list(Path(app.config['UPLOAD_FOLDER']).glob('*'))
        
        if len(remaining_docs) == 0:
            vector_store.clear_store()
        
        return jsonify({
            'success': True,
            'message': f'Deleted {filename}',
            'remaining_docs': len(remaining_docs)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/clear', methods=['POST'])
def clear_all():
    """Clear all documents and vector store"""
    try:
        vector_store.clear_store()
        
        documents_path = Path(app.config['UPLOAD_FOLDER'])
        for file_path in documents_path.glob('*'):
            if file_path.is_file():
                file_path.unlink()
        
        return jsonify({
            'success': True,
            'message': 'All documents cleared'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/new-session', methods=['POST'])
def create_new_session():
    """Create a new session with a fresh session ID"""
    try:
        # Generate new session ID
        new_session_id = secrets.token_hex(16)
        session['session_id'] = new_session_id
        
        logger.info(f"Created new session: {new_session_id}")
        
        return jsonify({
            'success': True,
            'session_id': new_session_id,
            'message': 'New session created'
        })
    except Exception as e:
        logger.error(f"Error creating new session: {e}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics"""
    try:
        stats = rag_engine.get_model_info()
        
        documents_path = Path(app.config['UPLOAD_FOLDER'])
        document_files = list(documents_path.glob('*'))
        
        stats['num_documents'] = len([f for f in document_files if f.is_file()])
        stats['num_sessions'] = len(session_manager.list_sessions())
        stats['current_session'] = get_session_id()
        
        return jsonify({
            'success': True,
            'stats': stats
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'rag_engine': 'ready',
        'vectors': vector_store.vector_store.index.ntotal,
        'sessions': len(session_manager.list_sessions())
    })


if __name__ == '__main__':
    print("=" * 70)
    print("        OFFLINE KNOWLEDGE ASSISTANT")
    print("=" * 70)
    print("\n🚀 Starting server at http://localhost:8001")
    print("📝 Make sure Ollama is running (ollama serve)")
    print("🤖 Model: gemma3:4b")
    print("📊 Embeddings: BGE-small (local)")
    print("💾 Vector Store: FAISS")
    print("💬 Session Memory: File-based")
    print("\n✨ Features:")
    print("   • Persistent conversation sessions")
    print("   • Multi-document indexing")
    print("   • Citation highlighting")
    print("   • 100% offline & private")
    print("\nPress Ctrl+C to stop the server\n")
    print("=" * 70 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=8001)

