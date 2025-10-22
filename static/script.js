// Offline Knowledge Assistant - Enhanced RAG with Sessions

class KnowledgeAssistant {
    constructor() {
        this.currentSessionId = null;
        this.hasDocuments = false;
        
        // DOM elements
        this.chatContainer = document.getElementById('chatContainer');
        this.queryInput = document.getElementById('queryInput');
        this.queryForm = document.getElementById('queryForm');
        this.askBtn = document.getElementById('askBtn');
        this.fileInput = document.getElementById('fileInput');
        this.documentsList = document.getElementById('documentsList');
        this.sessionsList = document.getElementById('sessionsList');
        this.vectorCount = document.getElementById('vectorCount');
        this.sessionCount = document.getElementById('sessionCount');
        this.loadingOverlay = document.getElementById('loadingOverlay');
        this.loadingMessage = document.getElementById('loadingMessage');
        this.clearChatBtn = document.getElementById('clearChatBtn');
        this.newSessionBtn = document.getElementById('newSessionBtn');
        this.exportSessionBtn = document.getElementById('exportSessionBtn');
        this.exportModal = document.getElementById('exportModal');
        this.closeExportModal = document.getElementById('closeExportModal');
        
        this.init();
    }

    init() {
        // File upload (basic handler for file input)
        this.fileInput.addEventListener('change', (e) => this.handleFileSelect(e));

        // Query form
        this.queryForm.addEventListener('submit', (e) => this.handleQuery(e));
        this.queryInput.addEventListener('input', () => {
            this.autoResizeTextarea();
            this.updateAskButton();
        });
        
        // Enter key handling
        this.queryInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                if (this.queryInput.value.trim() && this.hasDocuments) {
                    this.queryForm.dispatchEvent(new Event('submit'));
                }
            }
        });

        // Buttons
        this.clearChatBtn.addEventListener('click', () => this.clearChat());
        this.newSessionBtn.addEventListener('click', () => this.createNewSession());
        this.exportSessionBtn.addEventListener('click', () => this.showExportModal());
        this.closeExportModal.addEventListener('click', () => this.hideExportModal());
        
        // Export buttons
        document.querySelectorAll('.export-btn').forEach(btn => {
            btn.addEventListener('click', () => {
                this.exportSession(btn.dataset.format);
                this.hideExportModal();
            });
        });

        // Load initial data
        this.showInitialWelcome();
        this.loadDocuments();
        this.loadStats();
        this.loadSessions();
        
        // Periodic refresh
        setInterval(() => this.loadStats(), 30000);
    }
    
    showInitialWelcome() {
        // Show welcome message with upload area on initial load
        this.chatContainer.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-icon">🔒</div>
                <h2>Welcome to Your Offline Knowledge Assistant!</h2>
                <p>Upload a document to get started.</p>
                
                <!-- Upload Area Inside Chat -->
                <div class="upload-area-chat" id="uploadAreaChat">
                    <div class="upload-content">
                        <svg width="48" height="48" viewBox="0 0 48 48" fill="currentColor" opacity="0.3">
                            <path d="M24 6v28M12 18l12-12 12 12M6 34h36v8H6z"/>
                        </svg>
                        <p class="upload-title">Drop your document here</p>
                        <span class="upload-hint">or click to browse</span>
                        <span class="upload-formats">PDF, DOCX, TXT, CSV, MD</span>
                    </div>
                </div>
                
                <div class="features">
                    <div class="feature">
                        <span class="feature-icon">📄</span>
                        <span>One Document per Session</span>
                    </div>
                    <div class="feature">
                        <span class="feature-icon">🔒</span>
                        <span>Complete Isolation</span>
                    </div>
                    <div class="feature">
                        <span class="feature-icon">💾</span>
                        <span>100% Private & Offline</span>
                    </div>
                </div>
            </div>
        `;
        
        this.setupUploadArea();
    }

    async handleFileSelect(event) {
        const files = event.target.files;
        if (!files.length) return;

        this.showLoading('Uploading and processing document...');

        try {
            for (const file of files) {
                await this.uploadFile(file);
            }
            
            await this.loadDocuments();
            await this.loadStats();
            
            // Show success message in chat with document info
            this.showDocumentUploaded(files[0].name);
            
            this.showNotification(`Successfully processed ${files.length} file(s)`, 'success');
            this.fileInput.value = '';
            this.updateAskButton();
        } catch (error) {
            this.showNotification(`Upload failed: ${error.message}`, 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    showDocumentUploaded(filename) {
        // Replace welcome/upload area with document info
        this.chatContainer.innerHTML = `
            <div class="welcome-message">
                <div class="welcome-icon">✅</div>
                <h2>Document Ready!</h2>
                <p>You can now ask questions about your document.</p>
                
                <div class="document-info-chat">
                    <div class="doc-icon">📄</div>
                    <div class="doc-details">
                        <div class="doc-name">${this.escapeHtml(filename)}</div>
                        <div class="doc-status">✓ Indexed and ready</div>
                    </div>
                </div>
                
                <div class="features">
                    <div class="feature">
                        <span class="feature-icon">💬</span>
                        <span>Start asking questions below</span>
                    </div>
                    <div class="feature">
                        <span class="feature-icon">🔍</span>
                        <span>Smart context retrieval</span>
                    </div>
                    <div class="feature">
                        <span class="feature-icon">📚</span>
                        <span>Citation highlighting</span>
                    </div>
                </div>
            </div>
        `;
    }

    async uploadFile(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (!data.success) {
            // Special handling for "session already has document"
            if (data.has_document) {
                const createNew = confirm(
                    `This session already has: ${data.existing_document}\n\n` +
                    `Each session can only have ONE document.\n\n` +
                    `Create a new session to upload "${file.name}"?`
                );
                
                if (createNew) {
                    await this.createNewSession();
                    this.showNotification('New session created! Please upload again.', 'info');
                }
                throw new Error('Session already has a document');
            }
            
            throw new Error(data.error || 'Upload failed');
        }

        return data;
    }

    async loadDocuments() {
        try {
            const response = await fetch('/api/documents');
            const data = await response.json();

            if (data.success) {
                this.renderDocuments(data.documents);
                this.hasDocuments = data.count > 0;
                this.updateAskButton();
            }
        } catch (error) {
            console.error('Error loading documents:', error);
        }
    }

    renderDocuments(documents) {
        if (!documents.length) {
            this.documentsList.innerHTML = '<p class="empty-state">No documents</p>';
            return;
        }

        this.documentsList.innerHTML = documents.map(doc => `
            <div class="document-item">
                <div class="document-content">
                    <div class="document-name">
                        📄 ${this.escapeHtml(doc.name)}
                    </div>
                    <div class="document-meta">
                        ${this.formatFileSize(doc.size)}
                    </div>
                </div>
                <button class="delete-doc-btn" onclick="app.deleteDocument('${this.escapeHtml(doc.name)}')" title="Delete">
                    <svg width="16" height="16" fill="currentColor">
                        <path d="M3 6h10v8H3V6zm2-3h6v1h2v1H1V4h2V3z"/>
                    </svg>
                </button>
            </div>
        `).join('');
    }

    async loadSessions() {
        try {
            const response = await fetch('/api/sessions');
            const data = await response.json();

            if (data.success) {
                this.renderSessions(data.sessions);
                this.sessionCount.textContent = data.count;
            }
        } catch (error) {
            console.error('Error loading sessions:', error);
        }
    }

    renderSessions(sessions) {
        if (!sessions.length) {
            this.sessionsList.innerHTML = '<p class="empty-state">No sessions yet</p>';
            return;
        }

        this.sessionsList.innerHTML = sessions.map(session => `
            <div class="session-item ${session.session_id === this.currentSessionId ? 'active' : ''}" 
                 onclick="app.loadSession('${session.session_id}')">
                <div class="session-info">
                    <div class="session-name">${session.user_name || 'Session'}</div>
                    <div class="session-meta">
                        ${session.message_count} messages • ${this.formatDate(session.updated_at)}
                    </div>
                </div>
                <button class="delete-session-btn" onclick="event.stopPropagation(); app.deleteSession('${session.session_id}')" title="Delete">
                    ×
                </button>
            </div>
        `).join('');
    }

    async loadSession(sessionId) {
        this.showLoading('Loading session...');
        
        try {
            const response = await fetch(`/api/sessions/${sessionId}`);
            const data = await response.json();

            if (data.success) {
                this.currentSessionId = sessionId;
                this.chatContainer.innerHTML = '';
                
                data.history.forEach(entry => {
                    this.addMessage('user', entry.question, entry.timestamp);
                    this.addMessage('assistant', entry.answer, entry.timestamp, entry.sources);
                });
                
                // Reload documents for this session
                await this.loadDocuments();
                this.loadSessions();
                this.showNotification('Session loaded', 'success');
            }
        } catch (error) {
            this.showNotification('Failed to load session', 'error');
        } finally {
            this.hideLoading();
        }
    }

    async deleteSession(sessionId) {
        if (!confirm('Delete this session?')) return;

        try {
            const response = await fetch(`/api/sessions/${sessionId}`, {
                method: 'DELETE'
            });
            
            const data = await response.json();

            if (data.success) {
                if (sessionId === this.currentSessionId) {
                    await this.createNewSession();
                }
                await this.loadSessions();
                await this.loadStats();
                this.showNotification('Session deleted', 'success');
            }
        } catch (error) {
            this.showNotification('Failed to delete session', 'error');
        }
    }

    async createNewSession() {
        this.showLoading('Creating new session...');
        
        try {
            // Call backend to create new session
            const response = await fetch('/api/new-session', {
                method: 'POST'
            });
            const data = await response.json();
            
            if (data.success) {
                this.currentSessionId = data.session_id;
                
                // Show welcome message with upload area INSIDE chat
                this.chatContainer.innerHTML = `
                    <div class="welcome-message">
                        <div class="welcome-icon">🔒</div>
                        <h2>New Session Started!</h2>
                        <p>Upload a document to get started.</p>
                        
                        <!-- Upload Area Inside Chat -->
                        <div class="upload-area-chat" id="uploadAreaChat">
                            <div class="upload-content">
                                <svg width="48" height="48" viewBox="0 0 48 48" fill="currentColor" opacity="0.3">
                                    <path d="M24 6v28M12 18l12-12 12 12M6 34h36v8H6z"/>
                                </svg>
                                <p class="upload-title">Drop your document here</p>
                                <span class="upload-hint">or click to browse</span>
                                <span class="upload-formats">PDF, DOCX, TXT, CSV, MD</span>
                            </div>
                        </div>
                        
                        <div class="features">
                            <div class="feature">
                                <span class="feature-icon">📄</span>
                                <span>One Document per Session</span>
                            </div>
                            <div class="feature">
                                <span class="feature-icon">🔒</span>
                                <span>Complete Isolation</span>
                            </div>
                        </div>
                    </div>
                `;
                
                // Attach upload handlers to the new upload area
                this.setupUploadArea();
                
                // Reload documents (should be empty for new session)
                await this.loadDocuments();
                await this.loadSessions();
                await this.loadStats();
                
                this.showNotification('New session created - upload your document!', 'success');
            } else {
                throw new Error(data.error || 'Failed to create session');
            }
        } catch (error) {
            console.error('Error creating new session:', error);
            this.showNotification('Failed to create new session', 'error');
        } finally {
            this.hideLoading();
        }
    }
    
    setupUploadArea() {
        const uploadArea = document.getElementById('uploadAreaChat');
        if (!uploadArea) return;
        
        // Click to browse
        uploadArea.addEventListener('click', () => {
            this.fileInput.click();
        });
        
        // Drag and drop
        ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, (e) => {
                e.preventDefault();
                e.stopPropagation();
            });
        });
        
        ['dragenter', 'dragover'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.add('drag-over');
            });
        });
        
        ['dragleave', 'drop'].forEach(eventName => {
            uploadArea.addEventListener(eventName, () => {
                uploadArea.classList.remove('drag-over');
            });
        });
        
        uploadArea.addEventListener('drop', async (e) => {
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.fileInput.files = files;
                await this.handleFileSelect({ target: { files: files } });
            }
        });
    }

    async handleQuery(e) {
        e.preventDefault();

        const question = this.queryInput.value.trim();
        if (!question) return;

        this.queryInput.value = '';
        this.autoResizeTextarea();
        this.updateAskButton();

        const welcomeMsg = this.chatContainer.querySelector('.welcome-message');
        if (welcomeMsg) welcomeMsg.remove();

        this.addMessage('user', question);

        const thinkingId = this.addThinkingIndicator();

        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ question, k: 4 })
            });

            const data = await response.json();

            this.removeThinkingIndicator(thinkingId);

            if (data.success) {
                this.addMessage('assistant', data.answer, null, data.sources);
                await this.loadSessions();
                await this.loadStats();
            } else {
                this.addMessage('assistant', `Error: ${data.error}`);
            }
        } catch (error) {
            this.removeThinkingIndicator(thinkingId);
            this.addMessage('assistant', `Failed to get answer: ${error.message}`);
        }
    }

    addMessage(role, content, timestamp = null, sources = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${role}`;

        const avatar = role === 'user' ? '👤' : '🤖';
        const time = timestamp ? new Date(timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : 
                                 new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });

        let sourcesHtml = '';
        if (sources && sources.length > 0) {
            sourcesHtml = `
                <div class="message-sources">
                    <div class="sources-header">📚 Sources (${sources.length})</div>
                    ${sources.map(source => `
                        <div class="source-item">
                            <div class="source-name">${this.escapeHtml(source.source)} (chunk ${source.chunk_id})</div>
                            <div class="source-preview">${this.escapeHtml(source.text_preview)}</div>
                        </div>
                    `).join('')}
                </div>
            `;
        }

        messageDiv.innerHTML = `
            <div class="message-avatar">${avatar}</div>
            <div class="message-content">
                <div class="message-bubble">
                    <div class="message-text">${this.escapeHtml(content)}</div>
                    ${sourcesHtml}
                </div>
                <div class="message-time">${time}</div>
            </div>
        `;

        this.chatContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }

    addThinkingIndicator() {
        const thinkingId = 'thinking-' + Date.now();
        const thinkingDiv = document.createElement('div');
        thinkingDiv.className = 'message assistant';
        thinkingDiv.id = thinkingId;

        thinkingDiv.innerHTML = `
            <div class="message-avatar">🤖</div>
            <div class="message-content">
                <div class="message-bubble">
                    <div class="message-text">🤔 Thinking...</div>
                </div>
            </div>
        `;

        this.chatContainer.appendChild(thinkingDiv);
        this.scrollToBottom();

        return thinkingId;
    }

    removeThinkingIndicator(id) {
        const element = document.getElementById(id);
        if (element) element.remove();
    }

    async clearChat() {
        if (!confirm('Clear current conversation?')) return;

        if (this.currentSessionId) {
            try {
                const response = await fetch(`/api/sessions/${this.currentSessionId}/clear`, {
                    method: 'POST'
                });
                
                const data = await response.json();

                if (data.success) {
                    this.chatContainer.innerHTML = `
                        <div class="welcome-message">
                            <div class="welcome-icon">🔒</div>
                            <h2>Chat Cleared!</h2>
                            <p>Ask me anything about your documents.</p>
                        </div>
                    `;
                    this.showNotification('Chat cleared', 'success');
                }
            } catch (error) {
                this.showNotification('Failed to clear chat', 'error');
            }
        } else {
            await this.createNewSession();
        }
    }

    async deleteDocument(filename) {
        if (!confirm(`Delete "${filename}"?`)) return;

        this.showLoading('Deleting document...');

        try {
            const response = await fetch(`/api/documents/${encodeURIComponent(filename)}`, {
                method: 'DELETE'
            });
            const data = await response.json();

            if (data.success) {
                await this.loadDocuments();
                await this.loadStats();
                
                if (data.remaining_docs === 0) {
                    await this.createNewSession();
                }
                
                this.showNotification(`Deleted ${filename}`, 'success');
            }
        } catch (error) {
            this.showNotification(`Failed to delete: ${error.message}`, 'error');
        } finally {
            this.hideLoading();
        }
    }

    async clearAllDocuments() {
        if (!confirm('Clear all documents? This will also clear chat history.')) return;

        this.showLoading('Clearing all documents...');

        try {
            const response = await fetch('/api/clear', { method: 'POST' });
            const data = await response.json();

            if (data.success) {
                await this.loadDocuments();
                await this.loadStats();
                await this.createNewSession();
                this.showNotification('All documents cleared', 'success');
            }
        } catch (error) {
            this.showNotification(`Failed: ${error.message}`, 'error');
        } finally {
            this.hideLoading();
        }
    }

    async loadStats() {
        try {
            const response = await fetch('/api/stats');
            const data = await response.json();

            if (data.success) {
                this.vectorCount.textContent = data.stats.vector_store.total_vectors || 0;
                this.sessionCount.textContent = data.stats.num_sessions || 0;
                this.currentSessionId = data.stats.current_session;
            }
        } catch (error) {
            console.error('Error loading stats:', error);
        }
    }

    showExportModal() {
        this.exportModal.classList.add('active');
    }

    hideExportModal() {
        this.exportModal.classList.remove('active');
    }

    async exportSession(format) {
        if (!this.currentSessionId) {
            this.showNotification('No active session to export', 'error');
            return;
        }

        this.showLoading('Exporting session...');

        try {
            const response = await fetch(`/api/sessions/${this.currentSessionId}/export?format=${format}`);
            const data = await response.json();

            if (data.success) {
                const blob = new Blob([data.data], { type: 'text/plain' });
                const url = URL.createObjectURL(blob);
                const a = document.createElement('a');
                a.href = url;
                a.download = `session-${this.currentSessionId}.${format}`;
                a.click();
                URL.revokeObjectURL(url);
                
                this.showNotification('Session exported', 'success');
            }
        } catch (error) {
            this.showNotification('Export failed', 'error');
        } finally {
            this.hideLoading();
        }
    }

    updateAskButton() {
        const hasText = this.queryInput.value.trim().length > 0;
        this.askBtn.disabled = !(hasText && this.hasDocuments);
    }

    autoResizeTextarea() {
        this.queryInput.style.height = 'auto';
        this.queryInput.style.height = this.queryInput.scrollHeight + 'px';
    }

    scrollToBottom() {
        setTimeout(() => {
            this.chatContainer.scrollTop = this.chatContainer.scrollHeight;
        }, 100);
    }

    showLoading(message = 'Processing...') {
        this.loadingMessage.textContent = message;
        this.loadingOverlay.classList.add('active');
    }

    hideLoading() {
        this.loadingOverlay.classList.remove('active');
    }

    showNotification(message, type = 'info') {
        const notification = document.createElement('div');
        notification.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            background: ${type === 'success' ? '#48bb78' : type === 'error' ? '#f56565' : '#4299e1'};
            color: white;
            padding: 1rem 1.5rem;
            border-radius: 8px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            z-index: 1001;
            animation: slideIn 0.3s ease;
        `;
        notification.textContent = message;

        document.body.appendChild(notification);

        setTimeout(() => {
            notification.style.opacity = '0';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    formatFileSize(bytes) {
        if (bytes < 1024) return bytes + ' B';
        if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
        return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
    }

    formatDate(dateString) {
        const date = new Date(dateString);
        const now = new Date();
        const diff = now - date;
        
        if (diff < 60000) return 'Just now';
        if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
        if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
        return date.toLocaleDateString();
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize app
let app;
document.addEventListener('DOMContentLoaded', () => {
    app = new KnowledgeAssistant();
});

