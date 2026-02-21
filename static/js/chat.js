// Global variables
let isLoading = false;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeEventListeners();
    loadDocuments();
    loadStats();
});

// Initialize event listeners
function initializeEventListeners() {
    // File input change
    document.getElementById('fileInput').addEventListener('change', handleFileSelect);
    
    // Drag and drop
    const uploadArea = document.getElementById('uploadArea');
    uploadArea.addEventListener('dragover', handleDragOver);
    uploadArea.addEventListener('dragleave', handleDragLeave);
    uploadArea.addEventListener('drop', handleDrop);
    
    // Chat input enter key
    document.getElementById('chatInput').addEventListener('keypress', handleKeyPress);
}

// File handling functions
function handleFileSelect(event) {
    const files = event.target.files;
    uploadFiles(files);
}

function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.add('dragover');
}

function handleDragLeave(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
}

function handleDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    document.getElementById('uploadArea').classList.remove('dragover');
    
    const files = event.dataTransfer.files;
    uploadFiles(files);
}

function uploadFiles(files) {
    if (files.length === 0) return;
    
    showLoading();
    
    Array.from(files).forEach(file => {
        const formData = new FormData();
        formData.append('file', file);
        
        fetch('/api/upload', {
            method: 'POST',
            body: formData
        })
        .then(response => response.json())
        .then(data => {
            if (data.error) {
                showAlert('error', data.error);
            } else {
                showAlert('success', `File "${file.name}" uploaded successfully!`);
                loadDocuments();
                loadStats();
            }
        })
        .catch(error => {
            console.error('Error uploading file:', error);
            showAlert('error', 'Error uploading file');
        })
        .finally(() => {
            hideLoading();
        });
    });
}

// Chat functions
function sendMessage() {
    const input = document.getElementById('chatInput');
    const query = input.value.trim();
    
    if (!query || isLoading) return;
    
    // Add user message to chat
    addMessage(query, 'user');
    input.value = '';
    
    // Show typing indicator
    showTypingIndicator();
    
    // Send query to backend
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ query: query })
    })
    .then(response => response.json())
    .then(data => {
        hideTypingIndicator();
        
        if (data.error) {
            addMessage(`Error: ${data.error}`, 'ai');
        } else {
            addMessage(data.response, 'ai', data.sources);
        }
    })
    .catch(error => {
        hideTypingIndicator();
        console.error('Error sending message:', error);
        addMessage('Error: Failed to get response', 'ai');
    });
}

function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}

function addMessage(content, sender, sources = []) {
    const messagesContainer = document.getElementById('chatMessages');
    
    // Remove welcome message if it exists
    const welcomeMessage = messagesContainer.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}-message`;
    
    const messageContent = document.createElement('div');
    messageContent.className = 'message-content';
    messageContent.innerHTML = formatMessage(content);
    
    messageDiv.appendChild(messageContent);
    
    // Add sources if available
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.className = 'message-sources';
        sourcesDiv.innerHTML = `<strong>Sources:</strong> ${sources.join(', ')}`;
        messageDiv.appendChild(sourcesDiv);
    }
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function formatMessage(content) {
    // Simple markdown-like formatting
    return content
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\*(.*?)\*/g, '<em>$1</em>')
        .replace(/\n/g, '<br>');
}

function showTypingIndicator() {
    const messagesContainer = document.getElementById('chatMessages');
    
    const typingDiv = document.createElement('div');
    typingDiv.className = 'typing-indicator';
    typingDiv.id = 'typingIndicator';
    typingDiv.innerHTML = `
        <div class="typing-dots">
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
            <div class="typing-dot"></div>
        </div>
        <span style="margin-left: 10px;">AI is thinking...</span>
    `;
    
    messagesContainer.appendChild(typingDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function hideTypingIndicator() {
    const typingIndicator = document.getElementById('typingIndicator');
    if (typingIndicator) {
        typingIndicator.remove();
    }
}

// Document management functions
function loadDocuments() {
    fetch('/api/documents')
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            console.error('Error loading documents:', data.error);
            return;
        }
        
        const documentsList = document.getElementById('documentsList');
        
        if (data.documents && data.documents.length > 0) {
            documentsList.innerHTML = '';
            data.documents.forEach(doc => {
                const docDiv = document.createElement('div');
                docDiv.className = 'document-item';
                
                const icon = getFileIcon(doc.filename);
                const size = formatFileSize(doc.size);
                
                docDiv.innerHTML = `
                    <span><i class="${icon}"></i> ${doc.filename}</span>
                    <small>${size}</small>
                `;
                
                documentsList.appendChild(docDiv);
            });
        } else {
            documentsList.innerHTML = '<p class="text-muted">No documents uploaded yet</p>';
        }
    })
    .catch(error => {
        console.error('Error loading documents:', error);
    });
}

function loadStats() {
    fetch('/api/stats')
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            console.error('Error loading stats:', data.error);
            return;
        }
        
        document.getElementById('totalDocs').textContent = data.total_documents || 0;
    })
    .catch(error => {
        console.error('Error loading stats:', error);
    });
}

function clearDocuments() {
    if (!confirm('Are you sure you want to clear all documents? This action cannot be undone.')) {
        return;
    }
    
    showLoading();
    
    fetch('/api/clear', {
        method: 'DELETE'
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            showAlert('error', data.error);
        } else {
            showAlert('success', 'All documents cleared successfully');
            loadDocuments();
            loadStats();
            
            // Clear chat messages except welcome message
            const messagesContainer = document.getElementById('chatMessages');
            messagesContainer.innerHTML = `
                <div class="welcome-message">
                    <div class="message ai-message">
                        <div class="message-content">
                            <h6>Welcome to RAG Chatbot!</h6>
                            <p>Upload some documents and start asking questions about them. I'll provide answers based on the content of your uploaded files.</p>
                        </div>
                    </div>
                </div>
            `;
        }
    })
    .catch(error => {
        console.error('Error clearing documents:', error);
        showAlert('error', 'Error clearing documents');
    })
    .finally(() => {
        hideLoading();
    });
}

// Utility functions
function getFileIcon(filename) {
    const extension = filename.split('.').pop().toLowerCase();
    const iconMap = {
        'pdf': 'fas fa-file-pdf',
        'txt': 'fas fa-file-alt',
        'docx': 'fas fa-file-word'
    };
    return iconMap[extension] || 'fas fa-file';
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function showAlert(type, message) {
    // Create alert element
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type === 'error' ? 'danger' : 'success'} alert-dismissible fade show`;
    alertDiv.style.position = 'fixed';
    alertDiv.style.top = '20px';
    alertDiv.style.right = '20px';
    alertDiv.style.zIndex = '9999';
    alertDiv.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(alertDiv);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        if (alertDiv.parentNode) {
            alertDiv.parentNode.removeChild(alertDiv);
        }
    }, 5000);
}

function showLoading() {
    isLoading = true;
    const modal = new bootstrap.Modal(document.getElementById('loadingModal'));
    modal.show();
}

function hideLoading() {
    isLoading = false;
    const modal = bootstrap.Modal.getInstance(document.getElementById('loadingModal'));
    if (modal) {
        modal.hide();
    }
}
