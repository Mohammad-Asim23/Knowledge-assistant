# 🔒 Offline Knowledge Assistant

**Privacy-First Local RAG System with Persistent Memory**

A complete offline knowledge base assistant that remembers conversations, highlights citations, and runs 100% on your local machine with zero cloud dependencies.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Privacy](https://img.shields.io/badge/Privacy-100%25%20Local-green)
![Sessions](https://img.shields.io/badge/Sessions-Persistent-orange)

## ✨ **Key Features**

### 🔐 **Complete Privacy**
- **100% offline** - No internet required after setup
- **Zero telemetry** - No data tracking whatsoever
- **Local storage** - All data stays on your machine
- **No cloud APIs** - Everything runs locally

### 💾 **Persistent Session Memory**
- **Conversation persistence** across restarts
- **Multiple sessions** - Switch between different conversations
- **Session history** - Browse past conversations
- **Auto-save** - Every interaction saved automatically
- **Export sessions** - JSON, TXT, or Markdown format

### 📚 **Multi-Document Indexing**
- **Multiple documents** - Upload and search across all
- **Fast retrieval** - FAISS vector search
- **Smart chunking** - Intelligent document splitting
- **Document management** - Add, delete, organize

### 🎯 **Citation Highlighting**
- **Source tracking** - Know where answers come from
- **Chunk preview** - See exact text used
- **Confidence scores** - Similarity rankings
- **Multiple sources** - Combine information from many documents

### 🌟 **Enhanced Features**
- Session management UI
- Conversation history sidebar
- Document library panel
- Real-time stats
- Export capabilities
- Dark/light theme support

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│         User Interface (Web)            │
├─────────────────────────────────────────┤
│    Flask API with Session Management    │
├─────────────────────────────────────────┤
│  Session Manager │ Document Processor   │
│  (File Storage)  │ (Text Extraction)    │
├──────────────────┴──────────────────────┤
│  Vector Store (FAISS) │ Embeddings      │
│  (Similarity Search)  │ (BGE-small)     │
├───────────────────────┴─────────────────┤
│     RAG Engine + Gemma LLM (Ollama)    │
└─────────────────────────────────────────┘
```

## 📋 **Prerequisites**

### 1. Python 3.8+
```bash
python --version
```

### 2. Ollama with Gemma
```bash
# Install Ollama
brew install ollama  # macOS

# Pull Gemma model
ollama pull gemma3:4b
```

## 🚀 **Installation**

### 1. Navigate to project
```bash
cd offline-knowledge-assistant
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # macOS/Linux
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

## 🎮 **Usage**

### 1. Start Ollama
```bash
# In a separate terminal
ollama serve
```

### 2. Run the application
```bash
python app.py
```

### 3. Open browser
```
http://localhost:8000
```

## 🎯 **How to Use**

### **Managing Sessions**
1. **New Session**: Automatically created on first visit
2. **Switch Sessions**: Click on session in history sidebar
3. **Delete Session**: Hover and click delete icon
4. **Export Session**: Click export button, choose format

### **Working with Documents**
1. **Upload**: Drag-and-drop or click upload area
2. **Index**: Documents automatically indexed
3. **Search**: Ask questions about any document
4. **Delete**: Click × on individual documents

### **Asking Questions**
1. Type question in input box
2. Press Enter or click send
3. See answer with citations highlighted
4. Click citations to see source text
5. Continue conversation with context

### **Session Features**
- **Auto-save**: Every Q&A saved automatically
- **Resume**: Pick up where you left off
- **History**: Browse past conversations
- **Export**: Save conversations for later

## 📁 **Project Structure**

```
offline-knowledge-assistant/
├── app.py                    # Flask application
├── session_manager.py        # Session persistence
├── document_processor.py     # Document loading
├── embeddings.py            # Local embeddings
├── vector_store.py          # FAISS manager
├── rag_engine.py            # RAG system
├── requirements.txt         # Dependencies
├── README.md               # This file
│
├── templates/
│   └── index.html          # Web interface
│
├── static/
│   ├── style.css           # Styling
│   └── script.js           # Frontend logic
│
├── documents/              # Uploaded documents
├── vector_store/           # FAISS index
└── sessions/               # Saved sessions
```

## 🎨 **UI Features**

### Three-Panel Layout
1. **Left Sidebar**: Session history
2. **Center**: Chat interface
3. **Right Sidebar**: Documents & stats

### Citation Highlighting
- Source names clickable
- Preview on hover
- Color-coded by confidence
- Jump to document

### Session Management
- Browse history
- Quick switch
- Delete/export
- Search conversations

## ⚙️ **Configuration**

### Change Models
**`app.py`:**
```python
vector_store = VectorStoreManager(
    embedding_model='bge-base'  # More accurate
)

rag_engine = RAGEngine(
    vector_store,
    model="gemma3:8b"  # Larger model
)
```

### Adjust Chunk Size
**`app.py`:**
```python
document_processor = DocumentProcessor(
    chunk_size=1000,    # Larger chunks
    chunk_overlap=200   # More overlap
)
```

### Change Port
**`app.py`:**
```python
app.run(debug=True, host='0.0.0.0', port=5000)
```

## 🔧 **API Endpoints**

### Sessions
- `GET /api/sessions` - List all sessions
- `GET /api/sessions/<id>` - Get session history
- `DELETE /api/sessions/<id>` - Delete session
- `POST /api/sessions/<id>/clear` - Clear conversation
- `GET /api/sessions/<id>/export?format=json` - Export session

### Documents
- `POST /api/upload` - Upload document
- `GET /api/documents` - List documents
- `DELETE /api/documents/<filename>` - Delete document
- `POST /api/clear` - Clear all documents

### Query
- `POST /api/query` - Ask question (auto-saves to session)

### System
- `GET /api/stats` - System statistics
- `GET /health` - Health check

## 💡 **Advanced Features**

### Session Export Formats

**JSON** (Full data):
```json
{
  "session_id": "abc123",
  "conversation_history": [...]
}
```

**Markdown** (Human-readable):
```markdown
# Session: abc123

### 2025-10-13 15:30:00
**Q:** What is Python?
**A:** Python is a programming language...
```

**Text** (Simple):
```
Session: abc123
Q: What is Python?
A: Python is a programming language...
```

## 🎯 **Use Cases**

### 📖 **Personal Knowledge Base**
- Store and search personal notes
- Research archive
- Learning materials
- Reference library

### 💼 **Professional**
- Legal document review
- Medical record analysis
- Technical documentation
- Business intelligence

### 🎓 **Academic**
- Research papers
- Study materials
- Thesis research
- Literature review

### 🔍 **Investigation**
- Data analysis
- Report compilation
- Cross-reference checking
- Fact verification

## 🔒 **Privacy & Security**

✅ **100% Local Processing**
- All computation on your machine
- No network calls (except localhost)
- No cloud services

✅ **Data Storage**
- Documents: `documents/`
- Vector index: `vector_store/`
- Sessions: `sessions/`
- All in your control

✅ **No Tracking**
- No telemetry
- No analytics
- No logging to external services
- Complete data sovereignty

## 🚀 **Performance**

- **Query Response**: 3-10 seconds
- **Document Upload**: 2-5 seconds
- **Session Load**: <1 second
- **Vector Search**: <100ms
- **Session Save**: <10ms

## 🤝 **Contributing**

Ideas for enhancements:
- [ ] Full-text search within sessions
- [ ] Document preview panel
- [ ] Advanced filtering options
- [ ] Conversation branching
- [ ] Collaborative sessions
- [ ] Mobile-responsive design
- [ ] Voice input/output
- [ ] Multi-language support

## 📝 **License**

MIT License - Free to use and modify

## 🙏 **Acknowledgments**

- **Gemma** by Google DeepMind
- **Ollama** for local LLM inference
- **LangChain** for RAG orchestration
- **FAISS** by Facebook AI Research
- **BGE Embeddings** by BAAI

---

**🔒 Built with Privacy in Mind**

Your data, your machine, your control.

**🚀 Happy Knowledge Management!**


