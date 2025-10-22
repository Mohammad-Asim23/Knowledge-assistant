# 📄 One Document Per Session Model

## 🎯 **Simple Rule**

### **1 Session = 1 Document ONLY**

Each session can have **exactly ONE document**. To work with another document, create a new session.

---

## ✨ **How It Works**

### **Upload Your First Document**
1. Open the app
2. Upload a document (e.g., `ProjectA.pdf`)
3. **Upload area is now DISABLED** ✅
4. Message shows: "1 Document per session"
5. Ask questions about ProjectA.pdf

### **Want to Upload Another Document?**
1. Click the **"+"** button (New Session)
2. New session created with **empty** document list
3. **Upload area is now ENABLED** ✅
4. Upload your new document (e.g., `ProjectB.pdf`)
5. Ask questions about ProjectB.pdf

### **Switch Between Sessions**
1. Click any session in left sidebar
2. See that session's ONE document
3. Upload area disabled (session has document)
4. Ask questions about that specific document

---

## 📊 **Visual Flow**

```
┌─────────────────────────────────────────┐
│  Session 1                              │
│  ✅ ProjectA.pdf                        │
│  ❌ Upload DISABLED                     │
│  → Ask questions about ProjectA only    │
└─────────────────────────────────────────┘

        Click "+" (New Session)
                ↓

┌─────────────────────────────────────────┐
│  Session 2 (NEW)                        │
│  📭 No documents                        │
│  ✅ Upload ENABLED                      │
│  → Upload ProjectB.pdf                  │
│  → Now ask questions about ProjectB     │
└─────────────────────────────────────────┘

        Click "+" (New Session)
                ↓

┌─────────────────────────────────────────┐
│  Session 3 (NEW)                        │
│  📭 No documents                        │
│  ✅ Upload ENABLED                      │
│  → Upload ResearchPaper.pdf             │
│  → Ask questions about ResearchPaper    │
└─────────────────────────────────────────┘
```

---

## 🔒 **Complete Isolation**

### **Session A**
- Document: `Contract.pdf`
- Questions → Answers from Contract.pdf ONLY
- Cannot see documents from Session B or C

### **Session B**
- Document: `Proposal.pdf`
- Questions → Answers from Proposal.pdf ONLY
- Cannot see documents from Session A or C

### **Session C**
- Document: `Report.pdf`
- Questions → Answers from Report.pdf ONLY
- Cannot see documents from Session A or B

---

## 🎨 **UI Behavior**

### **When Session is Empty**
```
┌─────────────────────────┐
│   📁 Drop files here    │
│   PDF, DOCX, TXT...     │
│   ✅ ENABLED            │
└─────────────────────────┘
```

### **When Session Has Document**
```
┌─────────────────────────────────┐
│   📄 1 Document per session     │
│   Create new session to upload  │
│   ❌ DISABLED (grayed out)      │
└─────────────────────────────────┘

Documents (1):
📄 MyDocument.pdf [X]
```

---

## 🚀 **Typical Workflow**

### **Example: Working on 3 Different Projects**

#### **Monday Morning - Client Project**
```
1. Start app → Session 1 created automatically
2. Upload: client_contract.pdf
3. Ask: "What are the payment terms?"
4. Get answer from client_contract.pdf
```

#### **Monday Afternoon - Research Paper**
```
1. Click "+" → Session 2 created
2. Upload: research_paper.pdf
3. Ask: "What is the methodology?"
4. Get answer from research_paper.pdf
```

#### **Tuesday - Back to Client Project**
```
1. Click Session 1 in sidebar
2. See: client_contract.pdf (still there!)
3. Ask more questions about the contract
4. Continue where you left off
```

---

## ⚠️ **What Happens If You Try to Upload Again?**

### **Scenario: Upload Attempt in Session With Document**

1. Session has `Document1.pdf` already
2. You try to upload `Document2.pdf`
3. **Alert pops up:**
   ```
   This session already has: Document1.pdf
   
   Each session can only have ONE document.
   
   Create a new session to upload "Document2.pdf"?
   
   [Cancel] [OK]
   ```
4. Click **OK** → New session created automatically
5. Upload area enabled → Upload Document2.pdf
6. Success! ✅

---

## ✅ **Benefits**

### **1. Crystal Clear Organization** 📁
- One topic per session
- No confusion about which documents are active
- Easy to find specific document

### **2. Perfect Isolation** 🔒
- No cross-contamination
- Questions answered from correct document
- No mixing of unrelated information

### **3. Simple Mental Model** 🧠
- Easy to understand: 1 session = 1 document
- No complexity
- Clear boundaries

### **4. Fast & Relevant** ⚡
- Only one document to search
- Fastest possible queries
- Most relevant answers

---

## 📋 **Rules Summary**

| Action | Status | Result |
|--------|--------|--------|
| Upload to empty session | ✅ Allowed | Document added, upload disabled |
| Upload to session with doc | ❌ Blocked | Alert: Create new session? |
| Create new session | ✅ Always allowed | New empty session, upload enabled |
| Switch sessions | ✅ Always allowed | See that session's document |
| Delete document | ✅ Allowed | Upload re-enabled in that session |
| Ask questions | ✅ Allowed | Searches only session's document |

---

## 🎯 **Use Cases**

### **Legal Review**
```
Session 1: Contract_A.pdf
Session 2: Contract_B.pdf
Session 3: Contract_C.pdf
→ Review each contract separately, no mixing
```

### **Research Papers**
```
Session 1: Paper_ML.pdf
Session 2: Paper_DL.pdf
Session 3: Paper_NLP.pdf
→ Analyze each paper independently
```

### **Project Documentation**
```
Session 1: Requirements.pdf
Session 2: Design.pdf
Session 3: Implementation.pdf
→ Focus on each phase separately
```

### **Client Work**
```
Session 1: Client_A_Proposal.pdf
Session 2: Client_B_Proposal.pdf
Session 3: Client_C_Proposal.pdf
→ Never mix client documents
```

---

## 🔧 **Implementation Details**

### **Backend Validation**
```python
# Before upload, check if session has document
existing_docs = vector_store.get_session_documents(session_id)
if len(existing_docs) > 0:
    return error: "Session already has a document"
```

### **Frontend UI**
```javascript
// Disable upload area when document exists
if (hasDocument) {
    uploadArea.disabled = true
    uploadArea.text = "1 Document per session"
    uploadArea.hint = "Create new session to upload another"
}
```

### **Session Isolation**
```python
# Queries filtered by session_id
result = rag_engine.query(
    question, 
    session_id=current_session_id  # Only search this session!
)
```

---

## 📊 **Statistics**

Each session tracks:
- **Documents**: Always 0 or 1
- **Vectors**: Number of text chunks
- **Messages**: Conversation count

---

## 🎓 **Best Practices**

### **DO ✅**
- Create new session for each document
- Use descriptive session names (if implemented)
- Delete old sessions you don't need
- Switch sessions to work with different documents
- Keep related conversations in same session

### **DON'T ❌**
- Try to upload multiple documents to one session
- Mix unrelated topics in one session
- Keep hundreds of old sessions
- Forget which document is in which session

---

## 🐛 **Troubleshooting**

### **Q: Upload area is grayed out?**
**A:** Session already has a document. Click "+" for new session.

### **Q: Can't find my document?**
**A:** Check which session you're in. Click different sessions in sidebar.

### **Q: Want to replace document?**
**A:** Delete the current document, then upload new one. OR create new session.

### **Q: Lost track of sessions?**
**A:** Check session history sidebar - shows all sessions with message counts.

---

## 🚀 **Quick Reference**

```
🆕 New Session    → Click "+" button
📄 Upload Doc     → Drag & drop (if empty session)
💬 Ask Question   → Type and press Enter
🔄 Switch Session → Click session in sidebar
🗑️ Delete Doc     → Click X on document
🗑️ Delete Session → Hover session, click X
```

---

## 🎉 **Summary**

**The Golden Rule:**
> **1 Session = 1 Document**
> 
> Want another document? Create another session!

**Benefits:**
- ✅ Simple to understand
- ✅ Perfect isolation
- ✅ Fast queries
- ✅ Clear organization
- ✅ No confusion

**Perfect for:**
- Document-by-document analysis
- Project phase separation
- Client work isolation
- Research paper reviews
- Legal document analysis

---

## 🎊 **Ready to Use!**

Just restart your app and experience the clean, simple **one document per session** model:

```bash
python app.py
```

**Each document gets its own dedicated session!** 🚀



