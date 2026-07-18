/**
 * ONE SnaP booth - Admin Panel Module
 * QR Code Generation, Search, Session Management
 * ================================================
 */

// ─── State ────────────────────────────────────────
let currentDeleteId = null;
let currentQRId = null;

// ─── Search ───────────────────────────────────────
function searchSessions(query) {
    const cards = document.querySelectorAll('.session-card');
    const q = query.toLowerCase().trim();

    cards.forEach(card => {
        const id = card.dataset.sessionId.toLowerCase();
        if (!q || id.includes(q)) {
            card.style.display = '';
        } else {
            card.style.display = 'none';
        }
    });
}

// ─── QR Code ──────────────────────────────────────
function showQRCode(sessionId) {
    currentQRId = sessionId;
    const overlay = document.getElementById('qrModalOverlay');
    const container = document.getElementById('qrCodeContainer');
    const urlDisplay = document.getElementById('qrUrl');
    const sessionLabel = document.getElementById('qrSessionId');

    // Generate URL
    const baseUrl = document.body.dataset.baseUrl || window.location.origin;
    const galleryUrl = `${baseUrl}/gallery.php?id=${sessionId}`;

    sessionLabel.textContent = sessionId;
    urlDisplay.textContent = galleryUrl;

    // Clear previous QR
    container.innerHTML = '';

    // Generate QR code
    if (typeof QRCode !== 'undefined') {
        new QRCode(container, {
            text: galleryUrl,
            width: 200,
            height: 200,
            colorDark: '#1e3a8a',
            colorLight: '#ffffff',
            correctLevel: QRCode.CorrectLevel.H
        });
    } else {
        container.innerHTML = '<p style="color: var(--gray-500); font-size: 13px;">QR Code library tidak tersedia</p>';
    }

    overlay.classList.add('active');
}

function closeQRModal() {
    document.getElementById('qrModalOverlay').classList.remove('active');
}

function downloadQRCode() {
    const container = document.getElementById('qrCodeContainer');
    const canvas = container.querySelector('canvas');
    if (!canvas) {
        // Try img element
        const img = container.querySelector('img');
        if (img) {
            const link = document.createElement('a');
            link.download = `qrcode_${currentQRId}.png`;
            link.href = img.src;
            link.click();
        }
        return;
    }

    const link = document.createElement('a');
    link.download = `qrcode_${currentQRId}.png`;
    link.href = canvas.toDataURL('image/png');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// ─── Delete Session ───────────────────────────────
function confirmDelete(sessionId) {
    currentDeleteId = sessionId;
    document.getElementById('deleteSessionId').textContent = sessionId;
    document.getElementById('deleteModalOverlay').classList.add('active');
}

function closeDeleteModal() {
    document.getElementById('deleteModalOverlay').classList.remove('active');
    currentDeleteId = null;
}

function executeDelete() {
    if (!currentDeleteId) return;

    // Submit delete form
    const form = document.createElement('form');
    form.method = 'POST';
    form.style.display = 'none';

    const actionInput = document.createElement('input');
    actionInput.name = 'action';
    actionInput.value = 'delete_session';

    const idInput = document.createElement('input');
    idInput.name = 'session_id';
    idInput.value = currentDeleteId;

    form.appendChild(actionInput);
    form.appendChild(idInput);
    document.body.appendChild(form);
    form.submit();
}

// ─── Open Gallery ─────────────────────────────────
function openGallery(sessionId) {
    window.open(`gallery.php?id=${sessionId}`, '_blank');
}

// ─── Init ─────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    // Search input
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchSessions(e.target.value);
        });
    }

    // Close modals on overlay click
    document.getElementById('qrModalOverlay')?.addEventListener('click', (e) => {
        if (e.target === e.currentTarget) closeQRModal();
    });

    document.getElementById('deleteModalOverlay')?.addEventListener('click', (e) => {
        if (e.target === e.currentTarget) closeDeleteModal();
    });

    // Keyboard shortcuts
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeQRModal();
            closeDeleteModal();
        }
    });
});
