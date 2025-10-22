# 🚀 Offline Knowledge Assistant - Quick Start

Get your privacy-first knowledge base running in 5 minutes!

## Step 1: Install Dependencies

```bash
cd /Users/mac/dev/AI/offline-knowledge-assistant

# Install Python packages
pip install -r requirements.txt
```

## Step 2: Start Ollama

```bash
# In a separate terminal
ollama serve

# Verify Gemma model is available
ollama list
# If not listed:
ollama pull gemma3:4b
```

## Step 3: Run the Application

```bash
python app.py
```

You should see:
```
======================================================================
        OFFLINE KNOWLEDGE ASSISTANT
======================================================================

🚀 Starting server at http://localhost:8000
📝 Make sure Ollama is running (ollama serve)
🤖 Model: gemma3:4b
📊 Embeddings: BGE-small (local)
💾 Vector Store: FAISS
💬 Session Memory: File-based
```

## Step 4: Open Browser

Navigate to: **http://localhost:8000**

## 🎯 Quick Feature Tour

### 1. Upload Documents
- Drag and drop or click upload area
- Supports: PDF, DOCX, TXT, CSV, MD
- Wait for "Successfully processed" message

### 2. Ask Questions
- Type question in the input box
- Press Enter or click send
- See answer with source citations

### 3. View Session History
- Check sessions sidebar (left)
- Click on past sessions to load
- Export or delete as needed

### 4. Manage Documents
- See documents in sidebar (right)
- Click × to delete individual docs
- Stats updated in real-time

## ✨ Key Features to Try

### Persistent Sessions
- **Auto-saved**: Every Q&A automatically saved
- **Resume**: Close browser, come back later
- **Multiple sessions**: Switch between topics
- **Export**: Save as JSON, TXT, or Markdown

### Citation Tracking
- **Sources shown**: See which documents were used
- **Chunk previews**: Read exact text
- **Multiple sources**: Answers combine info

### Session Management
```bash
# List all sessions
curl http://localhost:8000/api/sessions

# Get session history
curl http://localhost:8000/api/sessions/<session_id>

# Export session
curl "http://localhost:8000/api/sessions/<session_id>/export?format=md"
```

## 📁 Directory Structure Created

After first run, you'll see:
```
offline-knowledge-assistant/
├── documents/          # Your uploaded files
├── vector_store/       # FAISS index
└── sessions/           # Saved conversations
    └── abc123.json    # Session files
```

## 🔧 **UI Setup** (If HTML Not Found)

If the web interface isn't showing, copy the UI files from the previous project:

```bash
# Copy templates
cp /Users/mac/dev/AI/gemma-rag-docs/templates/* /Users/mac/dev/AI/offline-knowledge-assistant/templates/

# Copy static files
cp -r /Users/mac/dev/AI/gemma-rag-docs/static/* /Users/mac/dev/AI/offline-knowledge-assistant/static/
```

Then restart the app.

## 🎓 Example Workflow

### Research Session
1. Upload research papers (PDFs)
2. Ask: "What are the main findings?"
3. Follow up: "How do these relate to X?"
4. Export session for your notes

### Document Analysis
1. Upload contracts/reports
2. Ask specific questions
3. Get answers with exact citations
4. Save session for reference

### Learning
1. Upload textbooks/materials
2. Ask study questions
3. Build understanding over time
4. Review past sessions

## 🔒 Privacy Notes

All data stays on your machine:
- **Documents**: `documents/` folder
- **Vectors**: `vector_store/` folder  
- **Sessions**: `sessions/` folder
- **No cloud**: Zero external API calls

To completely remove all data:
```bash
rm -rf documents/* vector_store/* sessions/*
```

## ⚡ Performance Tips

1. **First query is slow**: Downloads embedding model (~500MB)
2. **Subsequent queries**: Fast (3-10 seconds)
3. **More documents**: Slightly slower but still fast
4. **Chunk size**: Adjust in `app.py` if needed

## 🐛 Troubleshooting

### Can't connect to Ollama
```bash
# Make sure it's running
ollama serve

# Check
curl http://localhost:11434
```

### No UI showing
```bash
# Copy from previous project (see UI Setup above)
# Or create templates/static folders
```

### Documents not processing
```bash
# Check if pypdf is installed
pip install pypdf

# Restart app
```

## 🎉 You're Ready!

Start uploading documents and asking questions!

The system will:
- ✅ Auto-save every conversation
- ✅ Remember context between sessions
- ✅ Show you exact sources
- ✅ Keep everything private

**Enjoy your offline knowledge assistant!** 🚀

---

For detailed documentation, see [README.md](README.md)


