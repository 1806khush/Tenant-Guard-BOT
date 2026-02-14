// Global Session ID
let sessionId = localStorage.getItem('session_id');
if(sessionId === 'undefined' || sessionId === 'null') sessionId = null;

// DOM Elements - General
const widgetBtn = document.getElementById('chat-widget-btn');
const widgetContainer = document.getElementById('chat-widget-container');
const backdrop = document.getElementById('chat-backdrop');
const sidebar = document.getElementById('sidebar');
const mainContent = document.querySelector('.main-content');
const sessionList = document.getElementById('session-list');
const messagesDiv = document.getElementById('messages');
const userInput = document.getElementById('user-input');
const sendBtn = document.getElementById('send-btn');
const logoutBtn = document.getElementById('logout-btn');

// DOM Elements - Upload Modal
const modal = document.getElementById('upload-modal');
const uploadBtnTrigger = document.getElementById('upload-btn-trigger');
const closeModal = document.querySelector('.close-modal');
const dropArea = document.getElementById('drop-area');
const fileInput = document.getElementById('file-input');
const progressContainer = document.getElementById('progress-container');
const progressFill = document.querySelector('.progress-fill');
const progressText = document.getElementById('progress-text');

// ==========================================
//  FLOATING WIDGET TOGGLE
// ==========================================
let isWidgetOpen = false;

if (widgetBtn) {
    widgetBtn.addEventListener('click', () => {
        isWidgetOpen = !isWidgetOpen;
        
        if (isWidgetOpen) {
            widgetContainer.classList.add('active');
            backdrop.classList.add('active');
            widgetBtn.classList.add('active');
            widgetBtn.querySelector('i').className = 'fas fa-times';
            document.body.style.overflow = 'hidden';
        } else {
            widgetContainer.classList.remove('active');
            backdrop.classList.remove('active');
            widgetBtn.classList.remove('active');
            widgetBtn.querySelector('i').className = 'fas fa-comment-dots';
            document.body.style.overflow = '';
            if (sidebar) sidebar.classList.remove('open');
        }
    });
}

// Close widget when clicking backdrop
if (backdrop) {
    backdrop.addEventListener('click', () => {
        if (widgetBtn) widgetBtn.click();
    });
}

// ==========================================
//  SIDEBAR & SESSION LOGIC
// ==========================================

// Toggle Sidebar
if (document.getElementById('toggle-sidebar')) {
    document.getElementById('toggle-sidebar').addEventListener('click', () => {
        if(window.innerWidth >= 768) {
            sidebar.classList.toggle('closed');
            mainContent.classList.toggle('expanded');
        } else {
            sidebar.classList.toggle('open');
        }
    });
}

// Close Sidebar (Mobile)
if (document.getElementById('close-sidebar')) {
    document.getElementById('close-sidebar').addEventListener('click', () => {
        sidebar.classList.remove('open');
    });
}

// New Chat Button
if (document.getElementById('new-chat-btn')) {
    document.getElementById('new-chat-btn').addEventListener('click', async () => {
        try {
            const res = await fetch('/api/new-session', { method: 'POST' });
            const data = await res.json();
            sessionId = data.session_id;
            localStorage.setItem('session_id', sessionId);
            
            // Clear UI
            messagesDiv.innerHTML = '<div class="message assistant">Hello! New chat started. How can I help you today?</div>';
            
            // Refresh list
            loadSessions();
            if(window.innerWidth < 768) sidebar.classList.remove('open');
        } catch(err) {
            console.error(err);
        }
    });
}

// Load Session List
async function loadSessions() {
    try {
        const res = await fetch('/api/my-sessions');
        const data = await res.json();
        
        sessionList.innerHTML = '';
        if(!data.sessions || data.sessions.length === 0) {
            sessionList.innerHTML = '<div class="loading-small">No chat history yet</div>';
            return;
        }

        data.sessions.forEach(sess => {
            const div = document.createElement('div');
            div.className = `session-item ${sess.session_id === sessionId ? 'active' : ''}`;
            div.innerHTML = `
                <span class="session-title" onclick="switchSession('${sess.session_id}')">${sess.title}</span>
            `;
            sessionList.appendChild(div);
        });
    } catch(err) {
        console.error("Load sessions failed", err);
    }
}

// Switch Session
window.switchSession = async (id) => {
    sessionId = id;
    localStorage.setItem('session_id', id);
    loadSessions(); // Update active highlight
    
    messagesDiv.innerHTML = '<div class="loading-small">Loading conversation...</div>';
    
    try {
        const res = await fetch(`/api/session/${id}/messages`);
        const data = await res.json();
        
        messagesDiv.innerHTML = '';
        if(data.messages.length === 0) {
            messagesDiv.innerHTML = '<div class="message assistant">This conversation is empty.</div>';
        } else {
            data.messages.forEach(msg => displayMessage(msg.content, msg.role));
        }
    } catch(err) {
        messagesDiv.innerHTML = '<div class="error">Failed to load conversation history.</div>';
    }
    
    if(window.innerWidth < 768) sidebar.classList.remove('open');
};

// ==========================================
//  UPLOAD MODAL LOGIC
// ==========================================

// Open Modal
if (uploadBtnTrigger) {
    uploadBtnTrigger.addEventListener('click', () => {
        modal.classList.add('active');
    });
}

// Close Modal
if (closeModal) {
    closeModal.addEventListener('click', () => {
        modal.classList.remove('active');
    });
}

// Close modal when clicking outside
if (modal) {
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
}

// File Selection & Drag-n-Drop
if (dropArea) {
    dropArea.addEventListener('click', () => fileInput.click());
    
    fileInput.addEventListener('change', async (e) => {
        if (e.target.files.length > 0) {
            handleFileUpload(e.target.files[0]);
        }
    });

    dropArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropArea.style.borderColor = 'var(--accent-primary)';
        dropArea.style.background = 'rgba(16, 163, 127, 0.02)';
    });
    
    dropArea.addEventListener('dragleave', () => {
        dropArea.style.borderColor = '';
        dropArea.style.background = '';
    });
    
    dropArea.addEventListener('drop', (e) => {
        e.preventDefault();
        dropArea.style.borderColor = '';
        dropArea.style.background = '';
        if (e.dataTransfer.files.length > 0) {
            handleFileUpload(e.dataTransfer.files[0]);
        }
    });
}

// Upload Handler
async function handleFileUpload(file) {
    if (file.type !== 'application/pdf') {
        alert("Only PDF files are supported. Please select a PDF document.");
        return;
    }

    progressContainer.classList.remove('hidden');
    progressText.textContent = `Uploading ${file.name}...`;
    progressFill.style.width = '30%';

    const formData = new FormData();
    formData.append('file', file);

    try {
        const res = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await res.json();
        
        if (res.ok) {
            progressFill.style.width = '100%';
            progressText.textContent = "Upload complete!";
            setTimeout(() => {
                progressContainer.classList.add('hidden');
                progressFill.style.width = '0%';
            }, 1000);
        } else {
            progressText.textContent = "Error: " + (data.error || "Upload failed");
            progressFill.style.backgroundColor = '#ef4444';
        }
    } catch (err) {
        progressText.textContent = "Network error. Please try again.";
        progressFill.style.backgroundColor = '#ef4444';
    }
}

// ==========================================
//  LOGOUT & CHAT LOGIC
// ==========================================

// Logout
if (logoutBtn) {
    logoutBtn.addEventListener('click', async () => {
        if (confirm("Are you sure you want to logout?")) {
            try {
                // Send session_id to backend to mark it inactive
                await fetch('/api/logout', { 
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ session_id: sessionId })
                });
            } catch (err) {
                console.error("Logout error:", err);
            }
            
            // Clear local storage completely
            localStorage.removeItem('session_id');
            sessionId = null;
            
            // Redirect to login
            window.location.href = '/login';
        }
    });
}

// Auto-resize textarea
if (userInput) {
    userInput.addEventListener('input', function() {
        this.style.height = 'auto';
        this.style.height = Math.min(this.scrollHeight, 120) + 'px';
    });
}

// Send Message (Enter Key)
if (userInput) {
    userInput.addEventListener('keypress', function(event) {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault();
            sendMessage();
        }
    });
}

// Send Message (Button)
if (sendBtn) {
    sendBtn.addEventListener('click', sendMessage);
}

// Send Message Function (Updated for streaming - Day 33)
async function sendMessage() {
    const text = userInput.value.trim();
    if (!text) return;
    
    // Disable send button
    sendBtn.disabled = true;
    
    displayMessage(text, 'user');
    userInput.value = '';
    userInput.style.height = 'auto';
    
    // Show typing indicator
    const typingIndicator = document.getElementById('typing-indicator');
    if (typingIndicator) {
        typingIndicator.classList.add('active');
        messagesDiv.scrollTo({ top: messagesDiv.scrollHeight, behavior: 'smooth' });
    }
    
    try {
        // Create assistant message container for streaming
        const messageDiv = document.createElement('div');
        messageDiv.classList.add('message', 'assistant');
        messagesDiv.appendChild(messageDiv);
        
        // Hide typing indicator before streaming starts
        if (typingIndicator) {
            typingIndicator.classList.remove('active');
        }
        
        const response = await fetch('/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text, session_id: sessionId })
        });
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let fullResponse = '';
        let sources = [];
        
        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            
            const chunk = decoder.decode(value);
            const lines = chunk.split('\n');
            
            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    
                    if (data === '[DONE]') {
                        break;
                    }
                    
                    try {
                        const parsed = JSON.parse(data);
                        
                        if (parsed.content) {
                            fullResponse += parsed.content;
                            
                            // Update display with markdown
                            if (typeof marked !== 'undefined') {
                                messageDiv.innerHTML = marked.parse(fullResponse);
                            } else {
                                messageDiv.textContent = fullResponse;
                            }
                            
                            // Auto-scroll
                            messagesDiv.scrollTo({ top: messagesDiv.scrollHeight, behavior: 'smooth' });
                        }
                        
                        if (parsed.session_id && parsed.session_id !== sessionId) {
                            sessionId = parsed.session_id;
                            localStorage.setItem('session_id', sessionId);
                            loadSessions();
                        }
                        
                        if (parsed.sources) {
                            sources = parsed.sources;
                        }
                    } catch (e) {
                        console.error('Parse error:', e);
                    }
                }
            }
        }
        
        // Add sources if available
        if (sources && sources.length > 0) {
            const sourcesDiv = document.createElement('div');
            sourcesDiv.classList.add('sources');
            sourcesDiv.innerHTML = '<strong>📚 Sources:</strong><ul>' + 
                sources.map(s => `<li>${s}</li>`).join('') + 
                '</ul>';
            messageDiv.appendChild(sourcesDiv);
        }
        
    } catch (error) {
        console.error('Chat error:', error);
        
        // Hide typing indicator
        if (typingIndicator) {
            typingIndicator.classList.remove('active');
        }
        
        displayMessage('Sorry, I encountered an error. Please try again.', 'assistant');
    } finally {
        // Re-enable send button
        sendBtn.disabled = false;
    }
}

// Display Message (for non-streaming messages)
function displayMessage(content, role, sources = null) {
    const messageDiv = document.createElement('div');
    messageDiv.classList.add('message', role);
    
    // Markdown Parsing
    if (typeof marked !== 'undefined') {
        messageDiv.innerHTML = marked.parse(content);
    } else {
        messageDiv.textContent = content;
    }
    
    // Sources
    if (sources && sources.length > 0) {
        const sourcesDiv = document.createElement('div');
        sourcesDiv.classList.add('sources');
        sourcesDiv.innerHTML = '<strong>📚 Sources:</strong><ul>' + 
            sources.map(s => `<li>${s}</li>`).join('') + 
            '</ul>';
        messageDiv.appendChild(sourcesDiv);
    }
    
    messagesDiv.appendChild(messageDiv);
    messagesDiv.scrollTo({ top: messagesDiv.scrollHeight, behavior: 'smooth' });
}

// ==========================================
//  INITIALIZATION
// ==========================================
window.addEventListener('load', () => {
    loadSessions();
    if(sessionId && sessionId !== 'undefined' && sessionId !== 'null') {
        switchSession(sessionId);
    }
    
    // Auto-open widget on chat page
    if (window.location.pathname === '/chat-interface') {
        setTimeout(() => {
            if (widgetBtn && !isWidgetOpen) {
                widgetBtn.click();
            }
        }, 300);
    }
});

// Handle window resize
window.addEventListener('resize', () => {
    if (window.innerWidth >= 768 && sidebar) {
        sidebar.classList.remove('open');
    }
});