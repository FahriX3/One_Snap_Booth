<?php
/**
 * Photo Booth Gallery
 * Mobile-Friendly Gallery dengan Edit & Filter
 */

header("Access-Control-Allow-Origin: *");

// Konfigurasi
$base_folder = 'IOT';
$id = isset($_GET['id']) ? $_GET['id'] : '';

// Validasi ID
if (empty($id)) {
    die('<h2 style="text-align:center;margin-top:50px;font-family:Arial;">❌ ID Galeri tidak ditemukan!<br><small>Gunakan: gallery.php?id=[folder_id]</small></h2>');
}

// Path folder
$gallery_path = $base_folder . '/' . $id;

// Cek folder exist
if (!is_dir($gallery_path)) {
    die('<h2 style="text-align:center;margin-top:50px;font-family:Arial;">❌ Galeri tidak ditemukan!<br><small>Folder: ' . htmlspecialchars($id) . '</small></h2>');
}

// Ambil semua foto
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
    die('<h2 style="text-align:center;margin-top:50px;font-family:Arial;">📁 Galeri masih kosong!</h2>');
}

?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>📸 Photo Booth Gallery - <?php echo htmlspecialchars($id); ?></title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px 10px;
            color: #333;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
        }

        .header {
            text-align: center;
            color: white;
            margin-bottom: 30px;
            animation: fadeInDown 0.6s ease;
        }

        .header h1 {
            font-size: 2em;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }

        .header p {
            font-size: 1em;
            opacity: 0.9;
        }

        .gallery-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 30px;
        }

        @media (max-width: 480px) {
            .gallery-grid {
                grid-template-columns: repeat(2, 1fr);
                gap: 10px;
            }
        }

        .photo-item {
            position: relative;
            aspect-ratio: 1;
            border-radius: 15px;
            overflow: hidden;
            cursor: pointer;
            box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            animation: fadeInUp 0.6s ease backwards;
        }

        .photo-item:nth-child(1) { animation-delay: 0.1s; }
        .photo-item:nth-child(2) { animation-delay: 0.2s; }
        .photo-item:nth-child(3) { animation-delay: 0.3s; }
        .photo-item:nth-child(4) { animation-delay: 0.4s; }
        .photo-item:nth-child(5) { animation-delay: 0.5s; }
        .photo-item:nth-child(6) { animation-delay: 0.6s; }

        .photo-item:active {
            transform: scale(0.95);
        }

        .photo-item:hover {
            transform: scale(1.05);
            box-shadow: 0 8px 25px rgba(0,0,0,0.3);
        }

        .photo-item img {
            width: 100%;
            height: 100%;
            object-fit: cover;
        }

        .photo-overlay {
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            background: linear-gradient(to top, rgba(0,0,0,0.7), transparent);
            padding: 10px;
            color: white;
            font-size: 0.8em;
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .photo-item:hover .photo-overlay {
            opacity: 1;
        }

        /* Modal Viewer */
        .modal {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.95);
            z-index: 1000;
            animation: fadeIn 0.3s ease;
        }

        .modal.active {
            display: flex;
            flex-direction: column;
        }

        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 15px 20px;
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
        }

        .modal-title {
            color: white;
            font-size: 1.1em;
            font-weight: 600;
        }

        .btn-close {
            background: rgba(255,255,255,0.2);
            border: none;
            color: white;
            font-size: 1.5em;
            width: 40px;
            height: 40px;
            border-radius: 50%;
            cursor: pointer;
            transition: background 0.3s ease;
        }

        .btn-close:active {
            background: rgba(255,255,255,0.3);
        }

        .modal-content {
            flex: 1;
            display: flex;
            align-items: center;
            justify-content: center;
            padding: 20px;
            overflow: auto;
        }

        .canvas-container {
            position: relative;
            max-width: 100%;
            max-height: 100%;
        }

        #photoCanvas {
            max-width: 100%;
            max-height: calc(100vh - 250px);
            display: block;
            margin: 0 auto;
            border-radius: 10px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.5);
        }

        .modal-controls {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 15px;
            display: flex;
            flex-direction: column;
            gap: 15px;
        }

        .control-group {
            display: flex;
            flex-direction: column;
            gap: 10px;
        }

        .control-label {
            color: white;
            font-size: 0.9em;
            font-weight: 600;
            display: flex;
            align-items: center;
            gap: 5px;
        }

        .filter-buttons, .frame-buttons {
            display: flex;
            gap: 8px;
            overflow-x: auto;
            padding-bottom: 5px;
            -webkit-overflow-scrolling: touch;
        }

        .filter-buttons::-webkit-scrollbar, .frame-buttons::-webkit-scrollbar {
            height: 4px;
        }

        .filter-buttons::-webkit-scrollbar-thumb, .frame-buttons::-webkit-scrollbar-thumb {
            background: rgba(255,255,255,0.3);
            border-radius: 2px;
        }

        .btn-filter, .btn-frame {
            flex-shrink: 0;
            padding: 10px 20px;
            border: 2px solid rgba(255,255,255,0.3);
            background: rgba(255,255,255,0.1);
            color: white;
            border-radius: 20px;
            cursor: pointer;
            font-size: 0.9em;
            transition: all 0.3s ease;
            white-space: nowrap;
        }

        .btn-filter:active, .btn-frame:active {
            transform: scale(0.95);
        }

        .btn-filter.active, .btn-frame.active {
            background: rgba(255,255,255,0.3);
            border-color: white;
            font-weight: 600;
        }

        .action-buttons {
            display: flex;
            gap: 10px;
            margin-top: 10px;
        }

        .btn-action {
            flex: 1;
            padding: 15px;
            border: none;
            border-radius: 12px;
            font-size: 1em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
            gap: 8px;
        }

        .btn-download {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
        }

        .btn-download:active {
            transform: scale(0.95);
        }

        .btn-reset {
            background: rgba(255,255,255,0.2);
            color: white;
        }

        .btn-reset:active {
            transform: scale(0.95);
        }

        /* Navigation Arrows */
        .nav-arrow {
            position: fixed;
            top: 50%;
            transform: translateY(-50%);
            background: rgba(255,255,255,0.2);
            backdrop-filter: blur(10px);
            border: none;
            color: white;
            font-size: 2em;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            cursor: pointer;
            z-index: 1001;
            transition: background 0.3s ease;
        }

        .nav-arrow:active {
            background: rgba(255,255,255,0.3);
        }

        .nav-arrow.prev {
            left: 20px;
        }

        .nav-arrow.next {
            right: 20px;
        }

        @media (max-width: 768px) {
            .nav-arrow {
                width: 40px;
                height: 40px;
                font-size: 1.5em;
            }

            .nav-arrow.prev {
                left: 10px;
            }

            .nav-arrow.next {
                right: 10px;
            }
        }

        /* Animations */
        @keyframes fadeIn {
            from { opacity: 0; }
            to { opacity: 1; }
        }

        @keyframes fadeInDown {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        @keyframes fadeInUp {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        /* Loading Spinner */
        .loading {
            position: absolute;
            top: 50%;
            left: 50%;
            transform: translate(-50%, -50%);
            color: white;
            font-size: 1.2em;
        }

        .spinner {
            border: 4px solid rgba(255,255,255,0.3);
            border-top: 4px solid white;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📸 Photo Booth Gallery</h1>
            <p>Gallery ID: <?php echo htmlspecialchars($id); ?> • <?php echo count($photos); ?> Foto</p>
        </div>

        <div class="gallery-grid">
            <?php foreach ($photos as $index => $photo): ?>
                <div class="photo-item" onclick="openModal(<?php echo $index; ?>)">
                    <img src="<?php echo htmlspecialchars($gallery_path . '/' . $photo); ?>" 
                         alt="<?php echo htmlspecialchars($photo); ?>"
                         loading="lazy">
                    <div class="photo-overlay">
                        <div><?php echo htmlspecialchars(pathinfo($photo, PATHINFO_FILENAME)); ?></div>
                    </div>
                </div>
            <?php endforeach; ?>
        </div>
    </div>

    <!-- Modal Viewer -->
    <div id="photoModal" class="modal">
        <div class="modal-header">
            <div class="modal-title">📷 Photo Editor</div>
            <button class="btn-close" onclick="closeModal()">×</button>
        </div>

        <button class="nav-arrow prev" onclick="navigatePhoto(-1)">‹</button>
        <button class="nav-arrow next" onclick="navigatePhoto(1)">›</button>

        <div class="modal-content">
            <div class="canvas-container">
                <canvas id="photoCanvas"></canvas>
            </div>
        </div>

        <div class="modal-controls">
            <div class="control-group">
                <div class="control-label">✨ Filter</div>
                <div class="filter-buttons">
                    <button class="btn-filter active" data-filter="normal">Normal</button>
                    <button class="btn-filter" data-filter="grayscale">B&W</button>
                    <button class="btn-filter" data-filter="sepia">Sepia</button>
                    <button class="btn-filter" data-filter="vintage">Vintage</button>
                    <button class="btn-filter" data-filter="warm">Warm</button>
                    <button class="btn-filter" data-filter="cool">Cool</button>
                    <button class="btn-filter" data-filter="bright">Bright</button>
                    <button class="btn-filter" data-filter="contrast">Contrast</button>
                </div>
            </div>

            <div class="control-group">
                <div class="control-label">🖼️ Frame</div>
                <div class="frame-buttons">
                    <button class="btn-frame active" data-frame="none">Tanpa Frame</button>
                    <button class="btn-frame" data-frame="classic">Classic</button>
                    <button class="btn-frame" data-frame="polaroid">Polaroid</button>
                    <button class="btn-frame" data-frame="modern">Modern</button>
                    <button class="btn-frame" data-frame="vintage">Vintage</button>
                </div>
            </div>

            <div class="action-buttons">
                <button class="btn-action btn-reset" onclick="resetPhoto()">🔄 Reset</button>
                <button class="btn-action btn-download" onclick="downloadPhoto()">⬇️ Download</button>
            </div>
        </div>
    </div>

    <script>
        // Data foto dari PHP
        const photos = <?php echo json_encode(array_map(function($photo) use ($gallery_path) {
            return '/' .$gallery_path . '/' . $photo;
        }, $photos)); ?>;
        
        const photoNames = <?php echo json_encode(array_map(function($photo) {
            return pathinfo($photo, PATHINFO_FILENAME);
        }, $photos)); ?>;

        let currentPhotoIndex = 0;
        let currentImage = new Image();
        let originalImage = new Image();
        let currentFilter = 'normal';
        let currentFrame = 'none';
        
        const canvas = document.getElementById('photoCanvas');
        const ctx = canvas.getContext('2d');
        const modal = document.getElementById('photoModal');

        // Open Modal
        function openModal(index) {
            currentPhotoIndex = index;
            loadPhoto(photos[index]);
            modal.classList.add('active');
            document.body.style.overflow = 'hidden';
        }

        // Close Modal
        function closeModal() {
            modal.classList.remove('active');
            document.body.style.overflow = 'auto';
        }

        // Load Photo
        function loadPhoto(src) {
            const img = new Image();
            img.crossOrigin = 'anonymous';
            
            img.onload = function() {
                originalImage = img;
                currentImage = img;
                
                // Set canvas size
                const maxWidth = window.innerWidth - 40;
                const maxHeight = window.innerHeight - 300;
                
                let width = img.width;
                let height = img.height;
                
                if (width > maxWidth) {
                    height = (maxWidth / width) * height;
                    width = maxWidth;
                }
                
                if (height > maxHeight) {
                    width = (maxHeight / height) * width;
                    height = maxHeight;
                }
                
                canvas.width = width;
                canvas.height = height;
                
                resetPhoto();
            };
            
            img.src = src;
        }

        // Navigate Photos
        function navigatePhoto(direction) {
            currentPhotoIndex += direction;
            
            if (currentPhotoIndex < 0) {
                currentPhotoIndex = photos.length - 1;
            } else if (currentPhotoIndex >= photos.length) {
                currentPhotoIndex = 0;
            }
            
            loadPhoto(photos[currentPhotoIndex]);
        }

        // Apply Filter
        function applyFilter(filterType) {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            // Draw original image
            ctx.drawImage(originalImage, 0, 0, canvas.width, canvas.height);
            
            // Get image data
            const imageData = ctx.getImageData(0, 0, canvas.width, canvas.height);
            const data = imageData.data;
            
            switch(filterType) {
                case 'grayscale':
                    for (let i = 0; i < data.length; i += 4) {
                        const gray = data[i] * 0.3 + data[i + 1] * 0.59 + data[i + 2] * 0.11;
                        data[i] = data[i + 1] = data[i + 2] = gray;
                    }
                    break;
                    
                case 'sepia':
                    for (let i = 0; i < data.length; i += 4) {
                        const r = data[i], g = data[i + 1], b = data[i + 2];
                        data[i] = Math.min(255, r * 0.393 + g * 0.769 + b * 0.189);
                        data[i + 1] = Math.min(255, r * 0.349 + g * 0.686 + b * 0.168);
                        data[i + 2] = Math.min(255, r * 0.272 + g * 0.534 + b * 0.131);
                    }
                    break;
                    
                case 'vintage':
                    for (let i = 0; i < data.length; i += 4) {
                        const r = data[i], g = data[i + 1], b = data[i + 2];
                        data[i] = Math.min(255, r * 1.2);
                        data[i + 1] = Math.min(255, g * 0.9);
                        data[i + 2] = Math.min(255, b * 0.7);
                    }
                    break;
                    
                case 'warm':
                    for (let i = 0; i < data.length; i += 4) {
                        data[i] = Math.min(255, data[i] * 1.15);
                        data[i + 2] = data[i + 2] * 0.85;
                    }
                    break;
                    
                case 'cool':
                    for (let i = 0; i < data.length; i += 4) {
                        data[i] = data[i] * 0.85;
                        data[i + 2] = Math.min(255, data[i + 2] * 1.15);
                    }
                    break;
                    
                case 'bright':
                    for (let i = 0; i < data.length; i += 4) {
                        data[i] = Math.min(255, data[i] * 1.3);
                        data[i + 1] = Math.min(255, data[i + 1] * 1.3);
                        data[i + 2] = Math.min(255, data[i + 2] * 1.3);
                    }
                    break;
                    
                case 'contrast':
                    const factor = 1.5;
                    const intercept = 128 * (1 - factor);
                    for (let i = 0; i < data.length; i += 4) {
                        data[i] = Math.min(255, Math.max(0, data[i] * factor + intercept));
                        data[i + 1] = Math.min(255, Math.max(0, data[i + 1] * factor + intercept));
                        data[i + 2] = Math.min(255, Math.max(0, data[i + 2] * factor + intercept));
                    }
                    break;
            }
            
            ctx.putImageData(imageData, 0, 0);
            applyFrame(currentFrame);
        }

        // Apply Frame
        function applyFrame(frameType) {
            const padding = 20;
            const borderWidth = 15;
            
            switch(frameType) {
                case 'classic':
                    ctx.strokeStyle = '#fff';
                    ctx.lineWidth = borderWidth;
                    ctx.strokeRect(borderWidth/2, borderWidth/2, canvas.width - borderWidth, canvas.height - borderWidth);
                    break;
                    
                case 'polaroid':
                    // White border (top, left, right smaller; bottom larger)
                    ctx.fillStyle = '#fff';
                    ctx.fillRect(0, 0, canvas.width, 15);
                    ctx.fillRect(0, 0, 15, canvas.height);
                    ctx.fillRect(canvas.width - 15, 0, 15, canvas.height);
                    ctx.fillRect(0, canvas.height - 60, canvas.width, 60);
                    
                    // Subtle shadow
                    ctx.shadowColor = 'rgba(0,0,0,0.3)';
                    ctx.shadowBlur = 10;
                    ctx.shadowOffsetY = 5;
                    break;
                    
                case 'modern':
                    // Thin dark border
                    ctx.strokeStyle = '#333';
                    ctx.lineWidth = 3;
                    ctx.strokeRect(10, 10, canvas.width - 20, canvas.height - 20);
                    
                    // Corner accents
                    ctx.strokeStyle = '#667eea';
                    ctx.lineWidth = 4;
                    const cornerLength = 30;
                    
                    // Top-left
                    ctx.beginPath();
                    ctx.moveTo(10, 10 + cornerLength);
                    ctx.lineTo(10, 10);
                    ctx.lineTo(10 + cornerLength, 10);
                    ctx.stroke();
                    
                    // Top-right
                    ctx.beginPath();
                    ctx.moveTo(canvas.width - 10 - cornerLength, 10);
                    ctx.lineTo(canvas.width - 10, 10);
                    ctx.lineTo(canvas.width - 10, 10 + cornerLength);
                    ctx.stroke();
                    
                    // Bottom-left
                    ctx.beginPath();
                    ctx.moveTo(10, canvas.height - 10 - cornerLength);
                    ctx.lineTo(10, canvas.height - 10);
                    ctx.lineTo(10 + cornerLength, canvas.height - 10);
                    ctx.stroke();
                    
                    // Bottom-right
                    ctx.beginPath();
                    ctx.moveTo(canvas.width - 10 - cornerLength, canvas.height - 10);
                    ctx.lineTo(canvas.width - 10, canvas.height - 10);
                    ctx.lineTo(canvas.width - 10, canvas.height - 10 - cornerLength);
                    ctx.stroke();
                    break;
                    
                case 'vintage':
                    // Thick ornate border
                    ctx.strokeStyle = '#8B7355';
                    ctx.lineWidth = 20;
                    ctx.strokeRect(10, 10, canvas.width - 20, canvas.height - 20);
                    
                    // Inner border
                    ctx.strokeStyle = '#D4AF37';
                    ctx.lineWidth = 3;
                    ctx.strokeRect(25, 25, canvas.width - 50, canvas.height - 50);
                    break;
            }
            
            ctx.shadowColor = 'transparent';
            ctx.shadowBlur = 0;
            ctx.shadowOffsetY = 0;
        }

        // Reset Photo
        function resetPhoto() {
            currentFilter = 'normal';
            currentFrame = 'none';
            
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            ctx.drawImage(originalImage, 0, 0, canvas.width, canvas.height);
            
            // Reset buttons
            document.querySelectorAll('.btn-filter').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.filter === 'normal');
            });
            
            document.querySelectorAll('.btn-frame').forEach(btn => {
                btn.classList.toggle('active', btn.dataset.frame === 'none');
            });
        }

        // Download Photo
        function downloadPhoto() {
            const link = document.createElement('a');
            link.download = 'photobooth_' + photoNames[currentPhotoIndex] + '_edited.png';
            link.href = canvas.toDataURL('image/png');
            link.click();
        }

        // Filter Button Events
        document.querySelectorAll('.btn-filter').forEach(btn => {
            btn.addEventListener('click', function() {
                document.querySelectorAll('.btn-filter').forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                
                currentFilter = this.dataset.filter;
                
                if (currentFilter === 'normal') {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    ctx.drawImage(originalImage, 0, 0, canvas.width, canvas.height);
                    applyFrame(currentFrame);
                } else {
                    applyFilter(currentFilter);
                }
            });
        });

        // Frame Button Events
        document.querySelectorAll('.btn-frame').forEach(btn => {
            btn.addEventListener('click', function() {
                document.querySelectorAll('.btn-frame').forEach(b => b.classList.remove('active'));
                this.classList.add('active');
                
                currentFrame = this.dataset.frame;
                
                // Reapply filter then frame
                if (currentFilter === 'normal') {
                    ctx.clearRect(0, 0, canvas.width, canvas.height);
                    ctx.drawImage(originalImage, 0, 0, canvas.width, canvas.height);
                } else {
                    applyFilter(currentFilter);
                }
                
                if (currentFrame !== 'none') {
                    applyFrame(currentFrame);
                }
            });
        });

        // Keyboard Navigation
        document.addEventListener('keydown', function(e) {
            if (!modal.classList.contains('active')) return;
            
            if (e.key === 'ArrowLeft') {
                navigatePhoto(-1);
            } else if (e.key === 'ArrowRight') {
                navigatePhoto(1);
            } else if (e.key === 'Escape') {
                closeModal();
            }
        });

        // Close modal when clicking outside
        modal.addEventListener('click', function(e) {
            if (e.target === modal) {
                closeModal();
            }
        });

        // Touch swipe for navigation
        let touchStartX = 0;
        let touchEndX = 0;

        canvas.addEventListener('touchstart', function(e) {
            touchStartX = e.changedTouches[0].screenX;
        });

        canvas.addEventListener('touchend', function(e) {
            touchEndX = e.changedTouches[0].screenX;
            handleSwipe();
        });

        function handleSwipe() {
            if (touchEndX < touchStartX - 50) {
                navigatePhoto(1);
            }
            if (touchEndX > touchStartX + 50) {
                navigatePhoto(-1);
            }
        }
    </script>
</body>
</html>