// ==========================================
//  FLOATING WIDGET TOGGLE
// ==========================================
let isDocsWidgetOpen = false;

const docsWidgetBtn = document.getElementById('docs-widget-btn');
const docsWidgetContainer = document.getElementById('docs-widget-container');
const docsBackdrop = document.getElementById('docs-backdrop');

if (docsWidgetBtn) {
    docsWidgetBtn.addEventListener('click', () => {
        isDocsWidgetOpen = !isDocsWidgetOpen;
        
        if (isDocsWidgetOpen) {
            docsWidgetContainer.classList.add('active');
            docsBackdrop.classList.add('active');
            docsWidgetBtn.classList.add('active');
            docsWidgetBtn.querySelector('i').className = 'fas fa-times';
            document.body.style.overflow = 'hidden';
        } else {
            docsWidgetContainer.classList.remove('active');
            docsBackdrop.classList.remove('active');
            docsWidgetBtn.classList.remove('active');
            docsWidgetBtn.querySelector('i').className = 'fas fa-folder';
            document.body.style.overflow = '';
        }
    });
}

// Close widget when clicking backdrop
if (docsBackdrop) {
    docsBackdrop.addEventListener('click', () => {
        if (docsWidgetBtn) docsWidgetBtn.click();
    });
}

// ==========================================
//  DOCUMENTS FUNCTIONALITY
// ==========================================
document.addEventListener('DOMContentLoaded', () => {
    const list = document.getElementById('documents-list');
    const loading = document.getElementById('loading');
    const emptyState = document.getElementById('empty-state');

    // Auto-open widget on page load
    setTimeout(() => {
        if (docsWidgetBtn && !isDocsWidgetOpen) {
            docsWidgetBtn.click();
        }
    }, 300);

    // Fetch Documents
    async function fetchDocuments() {
        try {
            const res = await fetch('/api/my-documents');
            
            if (res.status === 401) {
                window.location.href = '/login';
                return;
            }
            
            const data = await res.json();
            renderDocuments(data.documents);
        } catch (err) {
            console.error(err);
            loading.innerHTML = `
                <i class="fas fa-exclamation-circle" style="font-size: 32px; margin-bottom: 12px; display: block; color: #dc2626;"></i>
                <span style="color: #dc2626;">Error loading documents. Please try again.</span>
            `;
        }
    }

    // Render Document List
    function renderDocuments(docs) {
        loading.classList.add('hidden');
        list.innerHTML = '';

        if (!docs || docs.length === 0) {
            emptyState.classList.remove('hidden');
            return;
        }

        emptyState.classList.add('hidden');
        list.classList.remove('hidden');

        docs.forEach((doc, index) => {
            const li = document.createElement('li');
            li.className = 'doc-item';
            li.style.animationDelay = `${index * 0.05}s`;
            
            // Format Date
            const date = new Date(doc.upload_date).toLocaleDateString('en-US', {
                year: 'numeric',
                month: 'short',
                day: 'numeric'
            });

            li.innerHTML = `
                <div class="doc-info">
                    <i class="fas fa-file-pdf doc-icon"></i>
                    <div class="doc-details">
                        <h3>${escapeHtml(doc.filename)}</h3>
                        <div class="doc-meta">
                            <span><i class="fas fa-calendar" style="margin-right: 4px;"></i>${date}</span>
                            <span class="status-badge status-${doc.processing_status}">${doc.processing_status}</span>
                        </div>
                    </div>
                </div>
                <button class="delete-btn" onclick="deleteDocument('${doc.upload_id}')" title="Delete Document" aria-label="Delete ${escapeHtml(doc.filename)}">
                    <i class="fas fa-trash-alt"></i>
                </button>
            `;
            list.appendChild(li);
        });
    }

    // Delete Document
    window.deleteDocument = async (uploadId) => {
        if (!confirm("Are you sure you want to delete this document? This action cannot be undone.")) {
            return;
        }

        try {
            const res = await fetch(`/api/delete-document/${uploadId}`, {
                method: 'DELETE'
            });

            if (res.ok) {
                // Refresh list with animation
                const docItem = event.target.closest('.doc-item');
                if (docItem) {
                    docItem.style.opacity = '0';
                    docItem.style.transform = 'translateX(20px)';
                    setTimeout(() => {
                        fetchDocuments();
                    }, 300);
                } else {
                    fetchDocuments();
                }
            } else {
                alert("Failed to delete document. Please try again.");
            }
        } catch (err) {
            console.error(err);
            alert("Error connecting to server. Please check your connection.");
        }
    };

    // Utility function to escape HTML
    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Initialize
    fetchDocuments();
});