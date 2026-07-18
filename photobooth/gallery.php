<?php
/**
 * ONE SnaP booth - Photo Gallery
 * Mobile-First Gallery dengan Filter, Frame & Strip Photo
 */

header("Access-Control-Allow-Origin: *");

// ─── Konfigurasi ──────────────────────────────────
$base_folder = 'IOT';
$id = isset($_GET['id']) ? preg_replace('/[^a-zA-Z0-9_-]/', '', $_GET['id']) : '';

// ─── Validasi ─────────────────────────────────────
if (empty($id)) {
    showError('ID Galeri tidak ditemukan!', 'Gunakan: gallery.php?id=[kode]');
    exit;
}

$gallery_path = $base_folder . '/' . $id;

if (!is_dir($gallery_path)) {
    showError('Galeri tidak ditemukan!', 'Kode: ' . htmlspecialchars($id));
    exit;
}

// ─── Ambil Foto ───────────────────────────────────
$allowed_ext = ['jpg', 'jpeg', 'png', 'gif', 'webp'];
$photos = [];
$files = scandir($gallery_path);

foreach ($files as $file) {
    $ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
    if (in_array($ext, $allowed_ext)) {
        $photos[] = $file;
    }
}

if (empty($photos)) {
    showError('Galeri masih kosong!', 'Belum ada foto di galeri ini');
    exit;
}

// ─── Error Page Function ──────────────────────────
function showError($title, $subtitle) {
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>ONE SnaP booth</title>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="assets/css/common.css">
    <link rel="stylesheet" href="assets/css/gallery.css">
</head>
<body>
    <div class="error-page">
        <div class="error-content">
            <div class="error-icon">😢</div>
            <h2><?php echo $title; ?></h2>
            <p><?php echo $subtitle; ?></p>
        </div>
    </div>
</body>
</html>
<?php
}
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0, user-scalable=yes">
    <title>📸 <?php echo htmlspecialchars($id); ?> - ONE SnaP booth Gallery</title>
    <meta name="description" content="Photo Gallery ONE SnaP booth - Lihat dan download foto photobooth dengan filter & frame keren!">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="assets/css/common.css">
    <link rel="stylesheet" href="assets/css/gallery.css">
</head>
<body id="galleryBody" class="gallery-page">

    <!-- ═══ Header ═══ -->
    <header class="gallery-header">
        <div class="container">
            <div class="gallery-header-inner">
                <img src="logo_transparant.png" alt="ONE SnaP booth" class="gallery-logo">
                <div class="gallery-header-info">
                    <div class="gallery-header-title">ONE SnaP booth</div>
                    <div class="gallery-header-meta">
                        <span>Kode: <?php echo htmlspecialchars($id); ?></span>
                        <span class="dot"></span>
                        <span><?php echo count($photos); ?> Foto</span>
                    </div>
                </div>
            </div>
        </div>
    </header>

    <main class="container">
        <!-- ═══ Action Bar ═══ -->
        <div class="action-bar">
            <button class="btn-strip-mode" id="btnStripMode" onclick="toggleStripMode()">
                <span class="icon">📸</span> Buat Strip Foto
            </button>
        </div>

        <!-- ═══ Photo Grid ═══ -->
        <div class="photo-grid" id="photoGrid">
            <?php foreach ($photos as $index => $photo): ?>
            <div class="photo-card" data-index="<?php echo $index; ?>" onclick="togglePhotoSelect(<?php echo $index; ?>, this)">
                <img src="<?php echo htmlspecialchars($gallery_path . '/' . $photo); ?>" 
                     alt="Foto <?php echo $index + 1; ?>"
                     loading="lazy">
                <div class="photo-card-number"><?php echo $index + 1; ?></div>
                <div class="photo-select-check"></div>
            </div>
            <?php endforeach; ?>
        </div>
    </main>

    <!-- ═══ Strip Selection Bar ═══ -->
    <div class="strip-selection-bar" id="stripSelectionBar">
        <div class="strip-bar-inner">
            <div class="strip-bar-info">
                <strong id="stripCount">0</strong> / <span id="stripTotal">4</span> foto dipilih
            </div>
            <button class="btn-create-strip" id="btnCreateStrip" onclick="openStripPreview()" disabled>
                Buat Strip ✨
            </button>
        </div>
    </div>

    <!-- ═══ Photo Viewer Modal ═══ -->
    <div class="viewer-overlay" id="viewerOverlay">
        <div class="viewer-header">
            <button class="viewer-btn" onclick="closeViewer()" aria-label="Tutup">
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M19 12H5M12 19l-7-7 7-7"/></svg>
            </button>
            <span class="viewer-header-title" id="viewerTitle">Foto 1 / 1</span>
            <button class="viewer-btn" onclick="closeViewer()" aria-label="Tutup">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
            </button>
        </div>

        <!-- Navigation Arrows -->
        <div class="viewer-photo-area">
            <button class="viewer-nav prev" onclick="navigatePhoto(-1)" aria-label="Sebelumnya">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="15 18 9 12 15 6"/></svg>
            </button>
            <canvas id="photoCanvas"></canvas>
            <button class="viewer-nav next" onclick="navigatePhoto(1)" aria-label="Selanjutnya">
                <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><polyline points="9 18 15 12 9 6"/></svg>
            </button>
        </div>

        <!-- Controls Bottom Sheet -->
        <div class="viewer-controls">
            <!-- Filters -->
            <div class="controls-section">
                <div class="controls-label">✨ Filter</div>
                <div class="filter-scroll" id="filterScroll"></div>
            </div>

            <!-- Frames -->
            <div class="controls-section">
                <div class="controls-label">🖼️ Bingkai</div>
                <div class="frame-scroll" id="frameScroll"></div>
            </div>

            <!-- Download Actions -->
            <div class="controls-section">
                <div class="download-actions">
                    <button class="btn-reset-photo" onclick="resetPhoto()" aria-label="Reset">🔄</button>
                    <button class="btn-download btn-download-framed" onclick="downloadWithFrame()">
                        ⬇️ + Bingkai
                    </button>
                    <button class="btn-download btn-download-original" onclick="downloadWithoutFrame()">
                        ⬇️ Tanpa Bingkai
                    </button>
                </div>
            </div>
        </div>
    </div>

    <!-- ═══ Strip Photo Modal ═══ -->
    <div class="strip-modal" id="stripModal">
        <div class="strip-modal-header">
            <h3>📸 Strip Foto</h3>
            <button class="viewer-btn" onclick="closeStripModal()" aria-label="Tutup">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
            </button>
        </div>

        <div class="strip-preview-area">
            <canvas id="stripCanvas"></canvas>
        </div>

        <div class="strip-modal-controls">
            <div class="strip-filter-scroll" id="stripFilterScroll"></div>
            <div class="strip-download-actions">
                <button class="btn-download btn-download-framed" onclick="downloadStrip()">
                    ⬇️ Download Strip
                </button>
            </div>
        </div>
    </div>

    <!-- ═══ Toast ═══ -->
    <div class="toast" id="toast"></div>

    <!-- ═══ JavaScript ═══ -->
    <script src="assets/js/gallery.js"></script>
    <script>
        // Initialize gallery with PHP data
        const photos = <?php echo json_encode(array_map(function($photo) use ($gallery_path) {
            return $gallery_path . '/' . $photo;
        }, $photos)); ?>;
        
        const photoNames = <?php echo json_encode(array_map(function($photo) {
            return pathinfo($photo, PATHINFO_FILENAME);
        }, $photos)); ?>;

        const galleryId = <?php echo json_encode($id); ?>;

        document.addEventListener('DOMContentLoaded', () => {
            initGallery(photos, photoNames, galleryId);
        });
    </script>
</body>
</html>