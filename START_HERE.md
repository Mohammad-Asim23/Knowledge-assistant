# 🚀 START HERE - One Document Per Session

## ✅ **What Changed**

Your Offline Knowledge Assistant now enforces:

> **1 Session = 1 Document ONLY**

To upload another document → Create a new session!

---

## 🎯 **Quick Test (1 Minute)**

### **Step 1: Start App**
```bash
cd /Users/mac/dev/AI/offline-knowledge-assistant
python app.py
```
**Open**: http://localhost:8001

### **Step 2: Upload First Document**
1. **Drag & drop** a PDF
2. **✅ Success!** Document appears
3. **Upload area now GRAYED OUT**
4. Message: "1 Document per session"

### **Step 3: Try to Upload Another** 
1. Try to drag another file
2. **❌ Blocked!** Alert appears:
   ```
   "This session already has a document.
   Create new session to upload?"
   ```
3. Click **OK** → New session created!

### **Step 4: Upload in New Session**
1. **Upload area ENABLED** again
2. Upload different document
3. Ask questions → Answers from NEW document only!

### **Step 5: Switch Back**
1. Click first session in sidebar
2. See original document
3. Ask questions → Answers from ORIGINAL document!

**Perfect isolation!** ✅

---

## 📊 **Visual Guide**

```
SESSION 1                      SESSION 2 (NEW)
├── Document: Project.pdf      ├── Document: Report.pdf
├── Upload: ❌ DISABLED        ├── Upload: ❌ DISABLED
└── Queries → Project.pdf      └── Queries → Report.pdf

SESSION 3 (NEW)
├── Document: None yet
├── Upload: ✅ ENABLED
└── Ready for new document!
```

---

## ✨ **Key Points**

1. **📄 One Document Max** - Each session can only have ONE document
2. **🔒 Complete Isolation** - Sessions can't see each other's documents
3. **➕ Create New Session** - Click "+" button for new document
4. **🚫 Auto-Block Upload** - Upload disabled after first document
5. **💡 Smart Prompts** - App suggests creating new session

---

## 🎯 **The Golden Rule**

```
Want to work with 3 documents?
→ Create 3 sessions!

Session 1 = Document A
Session 2 = Document B  
Session 3 = Document C
```

---

## 📝 **Quick Commands**

| Action | How To |
|--------|--------|
| **Upload document** | Drag & drop to upload area |
| **Create new session** | Click "+" button |
| **Switch sessions** | Click session in sidebar |
| **Delete document** | Click X on document |
| **Ask questions** | Type in input box |

---

## 🎉 **That's It!**

**Simple rule**: 1 session = 1 document

**Want another document?** Create another session!

---

## 📚 **More Info**

- **ONE_DOC_PER_SESSION.md** - Complete guide
- **FINAL_IMPLEMENTATION.md** - Technical details

---

**Enjoy your organized, isolated knowledge assistant!** 🚀



