/**
 * ONE SnaP booth - Gallery Module
 * Mobile-First Photo Gallery with Filters, Frames & Strip Photo
 * ============================================================
 */

// ─── Filter Definitions ───────────────────────────
const FILTERS = {
    normal:    { name: 'Normal',    css: 'none',                                                           icon: '✨' },
    grayscale: { name: 'B&W',       css: 'grayscale(100%)',                                                icon: '🖤' },
    sepia:     { name: 'Sepia',     css: 'sepia(100%)',                                                    icon: '🟤' },
    warm:      { name: 'Warm',      css: 'sepia(25%) saturate(140%) brightness(105%)',                      icon: '🔥' },
    cool:      { name: 'Cool',      css: 'saturate(80%) hue-rotate(15deg) brightness(103%)',                icon: '❄️' },
    bright:    { name: 'Bright',    css: 'brightness(125%) saturate(110%)',                                 icon: '☀️' },
    contrast:  { name: 'Contrast',  css: 'contrast(145%) saturate(110%)',                                  icon: '🌗' },
    vintage:   { name: 'Vintage',   css: 'sepia(35%) contrast(90%) brightness(92%) saturate(85%)',          icon: '📼' },
    fade:      { name: 'Fade',      css: 'contrast(82%) brightness(108%) saturate(70%)',                    icon: '🌫️' },
    dramatic:  { name: 'Dramatic',  css: 'contrast(140%) brightness(88%) saturate(125%)',                   icon: '🎭' },
    dreamy:    { name: 'Dreamy',    css: 'contrast(92%) brightness(108%) saturate(80%)',                    icon: '💫' },
    rose:      { name: 'Rosé',      css: 'sepia(18%) saturate(130%) hue-rotate(-8deg) brightness(104%)',    icon: '🌹' },
    emerald:   { name: 'Emerald',   css: 'sepia(15%) saturate(115%) hue-rotate(80deg) brightness(100%)',    icon: '💚' },
    sunset:    { name: 'Sunset',    css: 'sepia(25%) saturate(150%) hue-rotate(-18deg) brightness(96%)',    icon: '🌅' },
    ocean:     { name: 'Ocean',     css: 'sepia(15%) saturate(120%) hue-rotate(170deg) brightness(100%)',   icon: '🌊' },
    film:      { name: 'Film',      css: 'contrast(108%) brightness(96%) saturate(88%)',                    icon: '🎞️' }
};

// ─── State ────────────────────────────────────────
let state = {
    photos: [],
    photoNames: [],
    galleryId: '',
    currentIndex: 0,
    currentFilter: 'normal',
    currentFrame: 'none',
    selectedForStrip: [],
    isStripMode: false,
    stripFilter: 'normal',
    imageCache: {}
};

// ─── DOM References ───────────────────────────────
let DOM = {};

function initDOM() {
    DOM = {
        photoGrid: document.getElementById('photoGrid'),
        viewerOverlay: document.getElementById('viewerOverlay'),
        viewerTitle: document.getElementById('viewerTitle'),
        photoCanvas: document.getElementById('photoCanvas'),
        filterScroll: document.getElementById('filterScroll'),
        frameScroll: document.getElementById('frameScroll'),
        stripBar: document.getElementById('stripSelectionBar'),
        stripCount: document.getElementById('stripCount'),
        stripTotal: document.getElementById('stripTotal'),
        btnCreateStrip: document.getElementById('btnCreateStrip'),
        btnStripMode: document.getElementById('btnStripMode'),
        stripModal: document.getElementById('stripModal'),
        stripCanvas: document.getElementById('stripCanvas'),
        stripFilterScroll: document.getElementById('stripFilterScroll'),
        toast: document.getElementById('toast'),
        galleryBody: document.getElementById('galleryBody')
    };
}

// ─── Initialization ───────────────────────────────
function initGallery(photos, photoNames, galleryId) {
    state.photos = photos;
    state.photoNames = photoNames;
    state.galleryId = galleryId;

    initDOM();
    bindEvents();
}

// ─── Event Binding ────────────────────────────────
function bindEvents() {
    // Keyboard navigation
    document.addEventListener('keydown', (e) => {
        if (!DOM.viewerOverlay.classList.contains('active')) return;
        if (e.key === 'ArrowLeft') navigatePhoto(-1);
        else if (e.key === 'ArrowRight') navigatePhoto(1);
        else if (e.key === 'Escape') closeViewer();
    });

    // Touch swipe on viewer
    let touchStartX = 0, touchStartY = 0;
    const viewerArea = document.querySelector('.viewer-photo-area');
    if (viewerArea) {
        viewerArea.addEventListener('touchstart', (e) => {
            touchStartX = e.changedTouches[0].screenX;
            touchStartY = e.changedTouches[0].screenY;
        }, { passive: true });

        viewerArea.addEventListener('touchend', (e) => {
            const dx = e.changedTouches[0].screenX - touchStartX;
            const dy = e.changedTouches[0].screenY - touchStartY;
            if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > 50) {
                if (dx < 0) navigatePhoto(1);
                else navigatePhoto(-1);
            }
        }, { passive: true });
    }
}

// ─── Image Loading ────────────────────────────────
function loadImage(src) {
    return new Promise((resolve, reject) => {
        if (state.imageCache[src]) {
            resolve(state.imageCache[src]);
            return;
        }
        const img = new Image();
        img.crossOrigin = 'anonymous';
        img.onload = () => {
            state.imageCache[src] = img;
            resolve(img);
        };
        img.onerror = reject;
        img.src = src;
    });
}

// ─── Photo Viewer ─────────────────────────────────
async function openViewer(index) {
    state.currentIndex = index;
    state.currentFilter = 'normal';
    state.currentFrame = 'none';

    DOM.viewerOverlay.classList.add('active');
    document.body.style.overflow = 'hidden';

    await renderCurrentPhoto();
    generateFilterPreviews();
    updateFrameButtons();
    updateViewerTitle();
}

function closeViewer() {
    DOM.viewerOverlay.classList.remove('active');
    document.body.style.overflow = '';
}

function navigatePhoto(dir) {
    state.currentIndex += dir;
    if (state.currentIndex < 0) state.currentIndex = state.photos.length - 1;
    if (state.currentIndex >= state.photos.length) state.currentIndex = 0;

    state.currentFilter = 'normal';
    state.currentFrame = 'none';

    renderCurrentPhoto();
    generateFilterPreviews();
    updateFrameButtons();
    updateViewerTitle();
}

function updateViewerTitle() {
    if (DOM.viewerTitle) {
        DOM.viewerTitle.textContent = `Foto ${state.currentIndex + 1} / ${state.photos.length}`;
    }
}

// ─── Photo Rendering ──────────────────────────────
async function renderCurrentPhoto() {
    const src = state.photos[state.currentIndex];
    const img = await loadImage(src);
    renderToCanvas(DOM.photoCanvas, img, state.currentFilter, state.currentFrame, true);
}

function renderToCanvas(canvas, img, filter, frame, fitToScreen) {
    const ctx = canvas.getContext('2d');

    let w = img.naturalWidth;
    let h = img.naturalHeight;

    if (fitToScreen) {
        const maxW = window.innerWidth - 24;
        const maxH = window.innerHeight * 0.42;
        const scale = Math.min(maxW / w, maxH / h, 1);
        w = Math.round(w * scale);
        h = Math.round(h * scale);
    }

    canvas.width = w;
    canvas.height = h;

    // Draw image
    ctx.drawImage(img, 0, 0, w, h);

    // Apply pixel filter
    if (filter !== 'normal') {
        applyPixelFilter(ctx, canvas, filter);
    }

    // Apply frame
    if (frame !== 'none') {
        applyFrame(ctx, canvas, frame);
    }
}

// ─── Full Resolution Rendering ────────────────────
async function renderFullRes(filter, includeFrame) {
    const src = state.photos[state.currentIndex];
    const img = await loadImage(src);

    const canvas = document.createElement('canvas');
    canvas.width = img.naturalWidth;
    canvas.height = img.naturalHeight;
    const ctx = canvas.getContext('2d');

    ctx.drawImage(img, 0, 0);

    if (filter !== 'normal') {
        applyPixelFilter(ctx, canvas, filter);
    }

    if (includeFrame && state.currentFrame !== 'none') {
        applyFrame(ctx, canvas, state.currentFrame);
    }

    return canvas;
}

// ─── Pixel Filters ────────────────────────────────
function applyPixelFilter(ctx, canvas, filterName) {
    const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
    const data = imageData.data;

    switch (filterName) {
        case 'grayscale':
            for (let i = 0; i < data.length; i += 4) {
                const gray = data[i] * 0.299 + data[i+1] * 0.587 + data[i+2] * 0.114;
                data[i] = data[i+1] = data[i+2] = gray;
            }
            break;

        case 'sepia':
            for (let i = 0; i < data.length; i += 4) {
                const r = data[i], g = data[i+1], b = data[i+2];
                data[i]   = Math.min(255, r * 0.393 + g * 0.769 + b * 0.189);
                data[i+1] = Math.min(255, r * 0.349 + g * 0.686 + b * 0.168);
                data[i+2] = Math.min(255, r * 0.272 + g * 0.534 + b * 0.131);
            }
            break;

        case 'warm':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 1.12);
                data[i+1] = Math.min(255, data[i+1] * 1.02);
                data[i+2] = Math.max(0, data[i+2] * 0.85);
            }
            break;

        case 'cool':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.max(0, data[i] * 0.88);
                data[i+1] = Math.min(255, data[i+1] * 1.02);
                data[i+2] = Math.min(255, data[i+2] * 1.15);
            }
            break;

        case 'bright':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 1.25);
                data[i+1] = Math.min(255, data[i+1] * 1.25);
                data[i+2] = Math.min(255, data[i+2] * 1.25);
            }
            break;

        case 'contrast': {
            const factor = 1.45;
            const intercept = 128 * (1 - factor);
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, Math.max(0, data[i] * factor + intercept));
                data[i+1] = Math.min(255, Math.max(0, data[i+1] * factor + intercept));
                data[i+2] = Math.min(255, Math.max(0, data[i+2] * factor + intercept));
            }
            break;
        }

        case 'vintage':
            for (let i = 0; i < data.length; i += 4) {
                const r = data[i], g = data[i+1], b = data[i+2];
                data[i]   = Math.min(255, r * 1.18 + 10);
                data[i+1] = Math.min(255, g * 0.92 + 5);
                data[i+2] = Math.min(255, b * 0.72);
            }
            break;

        case 'fade':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 0.85 + 35);
                data[i+1] = Math.min(255, data[i+1] * 0.85 + 35);
                data[i+2] = Math.min(255, data[i+2] * 0.85 + 35);
            }
            break;

        case 'dramatic': {
            const f = 1.4;
            const ic = 128 * (1 - f);
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, Math.max(0, data[i] * f + ic)) * 0.92;
                data[i+1] = Math.min(255, Math.max(0, data[i+1] * f + ic)) * 0.88;
                data[i+2] = Math.min(255, Math.max(0, data[i+2] * f + ic)) * 0.85;
            }
            break;
        }

        case 'dreamy':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 0.95 + 20);
                data[i+1] = Math.min(255, data[i+1] * 0.92 + 18);
                data[i+2] = Math.min(255, data[i+2] * 1.05 + 10);
            }
            break;

        case 'rose':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 1.12 + 8);
                data[i+1] = Math.min(255, data[i+1] * 0.92);
                data[i+2] = Math.min(255, data[i+2] * 1.02 + 5);
            }
            break;

        case 'emerald':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.max(0, data[i] * 0.85);
                data[i+1] = Math.min(255, data[i+1] * 1.12 + 5);
                data[i+2] = Math.max(0, data[i+2] * 0.9);
            }
            break;

        case 'sunset':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.min(255, data[i] * 1.2 + 10);
                data[i+1] = Math.min(255, data[i+1] * 0.95 + 5);
                data[i+2] = Math.max(0, data[i+2] * 0.7);
            }
            break;

        case 'ocean':
            for (let i = 0; i < data.length; i += 4) {
                data[i]   = Math.max(0, data[i] * 0.75);
                data[i+1] = Math.min(255, data[i+1] * 1.0 + 5);
                data[i+2] = Math.min(255, data[i+2] * 1.2 + 15);
            }
            break;

        case 'film':
            for (let i = 0; i < data.length; i += 4) {
                const r = data[i], g = data[i+1], b = data[i+2];
                // Slight desaturation + green tint + lifted blacks
                const gray = r * 0.299 + g * 0.587 + b * 0.114;
                data[i]   = Math.min(255, r * 0.85 + gray * 0.15 + 5);
                data[i+1] = Math.min(255, g * 0.88 + gray * 0.12 + 8);
                data[i+2] = Math.min(255, b * 0.82 + gray * 0.18 + 3);
            }
            break;
    }

    ctx.putImageData(imageData, 0, 0);
}

// ─── Canvas Frames ────────────────────────────────
function applyFrame(ctx, canvas, frameName) {
    const w = canvas.width;
    const h = canvas.height;
    const scale = Math.min(w, h) / 400; // Scale frame elements relative to image size

    switch (frameName) {
        case 'classic': {
            const borderW = Math.max(8, Math.round(12 * scale));
            ctx.strokeStyle = '#ffffff';
            ctx.lineWidth = borderW;
            ctx.strokeRect(borderW / 2, borderW / 2, w - borderW, h - borderW);
            // Inner line
            ctx.strokeStyle = 'rgba(0,0,0,0.1)';
            ctx.lineWidth = Math.max(1, Math.round(1 * scale));
            ctx.strokeRect(borderW + 2, borderW + 2, w - (borderW + 2) * 2, h - (borderW + 2) * 2);
            break;
        }

        case 'polaroid': {
            const pad = Math.max(10, Math.round(18 * scale));
            const bottomPad = Math.max(40, Math.round(65 * scale));
            ctx.fillStyle = '#ffffff';
            ctx.fillRect(0, 0, w, pad); // top
            ctx.fillRect(0, 0, pad, h); // left
            ctx.fillRect(w - pad, 0, pad, h); // right
            ctx.fillRect(0, h - bottomPad, w, bottomPad); // bottom (larger)
            // Subtle text area
            ctx.fillStyle = 'rgba(0,0,0,0.04)';
            ctx.fillRect(pad, h - bottomPad + pad / 2, w - pad * 2, bottomPad - pad);
            break;
        }

        case 'modern': {
            const borderW = Math.max(2, Math.round(3 * scale));
            const offset = Math.max(8, Math.round(12 * scale));
            ctx.strokeStyle = '#1e3a8a';
            ctx.lineWidth = borderW;
            ctx.strokeRect(offset, offset, w - offset * 2, h - offset * 2);
            // Corner accents
            const cornerLen = Math.max(20, Math.round(35 * scale));
            ctx.strokeStyle = '#3b82f6';
            ctx.lineWidth = Math.max(3, Math.round(4 * scale));
            // Top-left
            ctx.beginPath();
            ctx.moveTo(offset, offset + cornerLen);
            ctx.lineTo(offset, offset);
            ctx.lineTo(offset + cornerLen, offset);
            ctx.stroke();
            // Top-right
            ctx.beginPath();
            ctx.moveTo(w - offset - cornerLen, offset);
            ctx.lineTo(w - offset, offset);
            ctx.lineTo(w - offset, offset + cornerLen);
            ctx.stroke();
            // Bottom-left
            ctx.beginPath();
            ctx.moveTo(offset, h - offset - cornerLen);
            ctx.lineTo(offset, h - offset);
            ctx.lineTo(offset + cornerLen, h - offset);
            ctx.stroke();
            // Bottom-right
            ctx.beginPath();
            ctx.moveTo(w - offset - cornerLen, h - offset);
            ctx.lineTo(w - offset, h - offset);
            ctx.lineTo(w - offset, h - offset - cornerLen);
            ctx.stroke();
            break;
        }

        case 'vintage-frame': {
            const outerW = Math.max(15, Math.round(22 * scale));
            ctx.strokeStyle = '#8B7355';
            ctx.lineWidth = outerW;
            ctx.strokeRect(outerW / 2, outerW / 2, w - outerW, h - outerW);
            // Inner gold line
            const innerOffset = outerW + Math.max(4, Math.round(6 * scale));
            ctx.strokeStyle = '#D4AF37';
            ctx.lineWidth = Math.max(2, Math.round(2.5 * scale));
            ctx.strokeRect(innerOffset, innerOffset, w - innerOffset * 2, h - innerOffset * 2);
            break;
        }

        case 'rounded': {
            // Draw rounded corner mask
            const radius = Math.max(15, Math.round(25 * scale));
            const borderW = Math.max(4, Math.round(6 * scale));

            // Create a rounded rect clip and clear outside
            ctx.save();
            ctx.globalCompositeOperation = 'destination-in';
            ctx.beginPath();
            roundRect(ctx, borderW, borderW, w - borderW * 2, h - borderW * 2, radius);
            ctx.fill();
            ctx.restore();

            // Draw border
            ctx.strokeStyle = '#ffffff';
            ctx.lineWidth = borderW;
            ctx.beginPath();
            roundRect(ctx, borderW / 2, borderW / 2, w - borderW, h - borderW, radius);
            ctx.stroke();
            break;
        }
    }
}

function roundRect(ctx, x, y, w, h, r) {
    ctx.moveTo(x + r, y);
    ctx.lineTo(x + w - r, y);
    ctx.quadraticCurveTo(x + w, y, x + w, y + r);
    ctx.lineTo(x + w, y + h - r);
    ctx.quadraticCurveTo(x + w, y + h, x + w - r, y + h);
    ctx.lineTo(x + r, y + h);
    ctx.quadraticCurveTo(x, y + h, x, y + h - r);
    ctx.lineTo(x, y + r);
    ctx.quadraticCurveTo(x, y, x + r, y);
    ctx.closePath();
}

// ─── Filter Previews ──────────────────────────────
function generateFilterPreviews() {
    if (!DOM.filterScroll) return;

    const src = state.photos[state.currentIndex];

    let html = '';
    for (const [key, filter] of Object.entries(FILTERS)) {
        const isActive = key === state.currentFilter ? ' active' : '';
        const cssFilter = filter.css === 'none' ? '' : `style="filter: ${filter.css}"`;
        html += `
            <div class="filter-item${isActive}" data-filter="${key}" onclick="selectFilter('${key}')">
                <div class="filter-preview">
                    <img src="${src}" ${cssFilter} loading="lazy" alt="${filter.name}">
                </div>
                <span>${filter.name}</span>
            </div>`;
    }

    DOM.filterScroll.innerHTML = html;
}

function selectFilter(filterName) {
    state.currentFilter = filterName;

    // Update UI
    DOM.filterScroll.querySelectorAll('.filter-item').forEach(el => {
        el.classList.toggle('active', el.dataset.filter === filterName);
    });

    renderCurrentPhoto();
}

// ─── Frame Selection ──────────────────────────────
function updateFrameButtons() {
    if (!DOM.frameScroll) return;

    const frames = [
        { key: 'none', name: 'Tanpa', icon: '⬜' },
        { key: 'classic', name: 'Classic', icon: '🖼️' },
        { key: 'polaroid', name: 'Polaroid', icon: '📸' },
        { key: 'modern', name: 'Modern', icon: '💠' },
        { key: 'vintage-frame', name: 'Vintage', icon: '🏛️' },
        { key: 'rounded', name: 'Rounded', icon: '⭕' }
    ];

    let html = '';
    for (const frame of frames) {
        const isActive = frame.key === state.currentFrame ? ' active' : '';
        html += `<button class="frame-option${isActive}" data-frame="${frame.key}" onclick="selectFrame('${frame.key}')">${frame.icon} ${frame.name}</button>`;
    }

    DOM.frameScroll.innerHTML = html;
}

function selectFrame(frameName) {
    state.currentFrame = frameName;

    DOM.frameScroll.querySelectorAll('.frame-option').forEach(el => {
        el.classList.toggle('active', el.dataset.frame === frameName);
    });

    renderCurrentPhoto();
}

// ─── Download Functions (Full Resolution) ─────────
async function downloadWithFrame() {
    showToast('⏳ Menyiapkan foto full resolusi...');

    try {
        const canvas = await renderFullRes(state.currentFilter, true);
        triggerDownload(canvas, `photobooth_${state.photoNames[state.currentIndex]}_framed.png`);
        showToast('✅ Foto berhasil didownload!');
    } catch (e) {
        showToast('❌ Gagal download foto');
        console.error(e);
    }
}

async function downloadWithoutFrame() {
    showToast('⏳ Menyiapkan foto full resolusi...');

    try {
        const canvas = await renderFullRes(state.currentFilter, false);
        triggerDownload(canvas, `photobooth_${state.photoNames[state.currentIndex]}.png`);
        showToast('✅ Foto berhasil didownload!');
    } catch (e) {
        showToast('❌ Gagal download foto');
        console.error(e);
    }
}

function triggerDownload(canvas, filename) {
    const link = document.createElement('a');
    link.download = filename;
    link.href = canvas.toDataURL('image/png');
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// ─── Reset Photo ──────────────────────────────────
function resetPhoto() {
    state.currentFilter = 'normal';
    state.currentFrame = 'none';
    renderCurrentPhoto();
    generateFilterPreviews();
    updateFrameButtons();
    showToast('🔄 Filter & bingkai direset');
}

// ─── Strip Photo Mode ─────────────────────────────
function toggleStripMode() {
    state.isStripMode = !state.isStripMode;
    state.selectedForStrip = [];

    const body = DOM.galleryBody || document.body;

    if (state.isStripMode) {
        body.classList.add('strip-mode');
        DOM.btnStripMode.classList.add('active');
        DOM.btnStripMode.innerHTML = '<span class="icon">✕</span> Batal Pilih';
    } else {
        body.classList.remove('strip-mode');
        DOM.btnStripMode.classList.remove('active');
        DOM.btnStripMode.innerHTML = '<span class="icon">📸</span> Buat Strip Foto';
        // Remove all selections
        document.querySelectorAll('.photo-card.selected').forEach(el => {
            el.classList.remove('selected');
            el.querySelector('.photo-select-check').textContent = '';
        });
    }

    updateStripBar();
}

function togglePhotoSelect(index, el) {
    if (!state.isStripMode) {
        openViewer(index);
        return;
    }

    const card = el.closest('.photo-card');
    const idx = state.selectedForStrip.indexOf(index);

    if (idx > -1) {
        // Deselect
        state.selectedForStrip.splice(idx, 1);
        card.classList.remove('selected');
    } else {
        // Select (max 4)
        if (state.selectedForStrip.length >= 4) {
            showToast('⚠️ Maksimal 4 foto untuk strip!');
            return;
        }
        state.selectedForStrip.push(index);
        card.classList.add('selected');
    }

    // Update numbering
    document.querySelectorAll('.photo-card').forEach(c => {
        const i = parseInt(c.dataset.index);
        const pos = state.selectedForStrip.indexOf(i);
        const check = c.querySelector('.photo-select-check');
        if (pos > -1) {
            check.textContent = pos + 1;
        } else {
            check.textContent = '';
        }
    });

    updateStripBar();
}

function updateStripBar() {
    if (DOM.stripCount) DOM.stripCount.textContent = state.selectedForStrip.length;
    if (DOM.btnCreateStrip) {
        DOM.btnCreateStrip.disabled = state.selectedForStrip.length < 2;
    }
}

// ─── Strip Photo Preview & Download ───────────────
async function openStripPreview() {
    if (state.selectedForStrip.length < 2) {
        showToast('⚠️ Pilih minimal 2 foto!');
        return;
    }

    state.stripFilter = 'normal';
    DOM.stripModal.classList.add('active');
    document.body.style.overflow = 'hidden';

    generateStripFilterButtons();
    await renderStrip();
}

function closeStripModal() {
    DOM.stripModal.classList.remove('active');
    document.body.style.overflow = '';
}

function generateStripFilterButtons() {
    if (!DOM.stripFilterScroll) return;

    const basicFilters = ['normal', 'grayscale', 'sepia', 'warm', 'cool', 'vintage', 'fade', 'film'];
    let html = '';

    for (const key of basicFilters) {
        const f = FILTERS[key];
        const isActive = key === state.stripFilter ? ' active' : '';
        html += `<button class="strip-filter-btn${isActive}" data-filter="${key}" onclick="selectStripFilter('${key}')">${f.icon} ${f.name}</button>`;
    }

    DOM.stripFilterScroll.innerHTML = html;
}

function selectStripFilter(filterName) {
    state.stripFilter = filterName;

    DOM.stripFilterScroll.querySelectorAll('.strip-filter-btn').forEach(el => {
        el.classList.toggle('active', el.dataset.filter === filterName);
    });

    renderStrip();
}

async function renderStrip() {
    showToast('⏳ Membuat strip foto...');

    // Load all selected images at full resolution
    const images = [];
    for (const idx of state.selectedForStrip) {
        const img = await loadImage(state.photos[idx]);
        images.push(img);
    }

    // Load logo
    let logoImg = null;
    try {
        logoImg = await loadImage('logo_transparant.png');
    } catch (e) {
        console.warn('Logo not found');
    }

    // Calculate strip dimensions
    // Target: all photos same width, stacked vertically
    const targetWidth = Math.max(...images.map(img => img.naturalWidth));
    const padding = Math.round(targetWidth * 0.04);
    const gap = Math.round(targetWidth * 0.02);
    const logoHeight = logoImg ? Math.round(targetWidth * 0.18) : 0;
    const logoGap = logoImg ? Math.round(targetWidth * 0.03) : 0;

    let totalHeight = padding; // top padding
    const photoHeights = [];

    for (const img of images) {
        const scale = targetWidth / img.naturalWidth;
        const h = Math.round(img.naturalHeight * scale);
        photoHeights.push(h);
        totalHeight += h + gap;
    }
    totalHeight -= gap; // remove last gap
    totalHeight += logoGap + logoHeight + padding; // logo + bottom padding

    const stripWidth = targetWidth + padding * 2;
    const stripHeight = totalHeight;

    // Draw strip
    const canvas = DOM.stripCanvas;
    canvas.width = stripWidth;
    canvas.height = stripHeight;
    const ctx = canvas.getContext('2d');

    // White background
    ctx.fillStyle = '#ffffff';
    ctx.fillRect(0, 0, stripWidth, stripHeight);

    // Draw each photo
    let y = padding;
    for (let i = 0; i < images.length; i++) {
        const img = images[i];
        const pw = targetWidth;
        const ph = photoHeights[i];

        // Draw photo
        ctx.drawImage(img, padding, y, pw, ph);

        // Apply filter to this photo area
        if (state.stripFilter !== 'normal') {
            const photoData = ctx.getImageData(padding, y, pw, ph);
            applyPixelFilterToData(photoData, state.stripFilter);
            ctx.putImageData(photoData, padding, y);
        }

        y += ph + gap;
    }

    // Draw logo
    if (logoImg) {
        y = y - gap + logoGap;
        const logoW = Math.round(targetWidth * 0.4);
        const logoH = Math.round(logoW * (logoImg.naturalHeight / logoImg.naturalWidth));
        const logoX = (stripWidth - logoW) / 2;
        ctx.drawImage(logoImg, logoX, y, logoW, logoH);
    }

    showToast('✅ Strip foto siap!');
}

// Apply filter to raw ImageData
function applyPixelFilterToData(imageData, filterName) {
    const tempCanvas = document.createElement('canvas');
    tempCanvas.width = imageData.width;
    tempCanvas.height = imageData.height;
    const tempCtx = tempCanvas.getContext('2d');
    tempCtx.putImageData(imageData, 0, 0);
    applyPixelFilter(tempCtx, tempCanvas, filterName);
    const newData = tempCtx.getImageData(0, 0, tempCanvas.width, tempCanvas.height);
    imageData.data.set(newData.data);
}

async function downloadStrip() {
    showToast('⏳ Menyiapkan strip full resolusi...');

    try {
        const dataUrl = DOM.stripCanvas.toDataURL('image/png');
        const link = document.createElement('a');
        link.download = `photostrip_${state.galleryId}_${Date.now()}.png`;
        link.href = dataUrl;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        showToast('✅ Strip foto berhasil didownload!');
    } catch (e) {
        showToast('❌ Gagal download strip');
        console.error(e);
    }
}

// ─── Toast Notification ───────────────────────────
let toastTimeout = null;

function showToast(message) {
    if (!DOM.toast) return;
    if (toastTimeout) clearTimeout(toastTimeout);

    DOM.toast.textContent = message;
    DOM.toast.classList.add('show');

    toastTimeout = setTimeout(() => {
        DOM.toast.classList.remove('show');
    }, 2500);
}
