<?php
/**
 * ONE SnaP booth - Admin Panel
 * Halaman admin tersembunyi untuk mengelola semua session foto
 * Akses: admin.php (hidden, no links from anywhere)
 */

require_once 'config.php';

// ─── Handle Actions ───────────────────────────────

// Logout
if (isset($_GET['logout'])) {
    session_unset();
    session_destroy();
    header('Location: admin.php');
    exit;
}

// Login attempt
$loginError = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['password'])) {
    if (!checkBruteForce()) {
        $loginError = 'Terlalu banyak percobaan. Coba lagi dalam 15 menit.';
    } else if ($_POST['password'] === ADMIN_PASSWORD) {
        $_SESSION['admin_logged_in'] = true;
        $_SESSION['admin_last_activity'] = time();
        clearLoginAttempts();
        header('Location: admin.php');
        exit;
    } else {
        recordLoginAttempt();
        $loginError = 'Password salah!';
    }
}

// Delete session
if ($_SERVER['REQUEST_METHOD'] === 'POST' && isset($_POST['action']) && $_POST['action'] === 'delete_session' && isAdminLoggedIn()) {
    $deleteId = preg_replace('/[^a-zA-Z0-9_-]/', '', $_POST['session_id'] ?? '');
    if (!empty($deleteId)) {
        $deletePath = BASE_PHOTO_DIR . '/' . $deleteId;
        if (is_dir($deletePath)) {
            // Delete all files in directory
            $files = glob($deletePath . '/*');
            foreach ($files as $file) {
                if (is_file($file)) unlink($file);
            }
            rmdir($deletePath);
        }
    }
    header('Location: admin.php');
    exit;
}

// ─── Check Auth ───────────────────────────────────
if (!isAdminLoggedIn()):
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login</title>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="assets/css/common.css">
    <link rel="stylesheet" href="assets/css/admin.css">
</head>
<body>
    <div class="login-page">
        <div class="login-card">
            <div class="login-icon">🔐</div>
            <h2>Akses Terbatas</h2>
            <p class="login-subtitle">Masukkan password untuk melanjutkan</p>

            <?php if ($loginError): ?>
            <div class="login-error">
                ⚠️ <?php echo htmlspecialchars($loginError); ?>
            </div>
            <?php endif; ?>

            <form method="POST" class="login-form" id="loginForm">
                <div class="input-group">
                    <label for="password">Password</label>
                    <input type="password" name="password" id="password" placeholder="••••••••" required autofocus autocomplete="current-password">
                </div>
                <button type="submit" class="btn-login">Masuk</button>
            </form>
        </div>
    </div>
</body>
</html>
<?php
exit;
endif;

// ─── Admin Dashboard ──────────────────────────────
$sessions = getAllSessions();
$totalPhotos = array_sum(array_column($sessions, 'count'));
$totalSessions = count($sessions);

// Calculate disk usage
$totalSize = 0;
foreach ($sessions as $session) {
    foreach ($session['photos'] as $photo) {
        $filepath = $session['path'] . '/' . $photo;
        if (file_exists($filepath)) {
            $totalSize += filesize($filepath);
        }
    }
}

function formatSize($bytes) {
    if ($bytes >= 1073741824) return number_format($bytes / 1073741824, 1) . ' GB';
    if ($bytes >= 1048576) return number_format($bytes / 1048576, 1) . ' MB';
    if ($bytes >= 1024) return number_format($bytes / 1024, 1) . ' KB';
    return $bytes . ' B';
}

function formatDate($timestamp) {
    return date('d M Y, H:i', $timestamp);
}

$baseUrl = getBaseUrl();
?>
<!DOCTYPE html>
<html lang="id">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=5.0">
    <title>Admin Panel - ONE SnaP booth</title>
    <meta name="robots" content="noindex, nofollow">
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="assets/css/common.css">
    <link rel="stylesheet" href="assets/css/admin.css">
</head>
<body class="admin-page" data-base-url="<?php echo htmlspecialchars($baseUrl); ?>">

    <!-- ═══ Header ═══ -->
    <header class="admin-header">
        <div class="container">
            <div class="admin-header-inner">
                <div class="admin-header-left">
                    <img src="logo_transparant.png" alt="ONE SnaP booth" style="width:36px;height:36px;object-fit:contain;border-radius:var(--radius-sm);">
                    <h1>Admin Panel</h1>
                </div>
                <a href="admin.php?logout=1" class="btn-logout">Logout ↗</a>
            </div>
        </div>
    </header>

    <main class="container">
        <!-- ═══ Stats ═══ -->
        <div class="stats-bar">
            <div class="stat-card">
                <div class="stat-value"><?php echo $totalSessions; ?></div>
                <div class="stat-label">Session</div>
            </div>
            <div class="stat-card">
                <div class="stat-value"><?php echo $totalPhotos; ?></div>
                <div class="stat-label">Foto</div>
            </div>
            <div class="stat-card">
                <div class="stat-value"><?php echo formatSize($totalSize); ?></div>
                <div class="stat-label">Storage</div>
            </div>
        </div>

        <!-- ═══ Search ═══ -->
        <div class="search-bar">
            <span class="search-icon">🔍</span>
            <input type="text" id="searchInput" placeholder="Cari kode session..." autocomplete="off">
        </div>

        <!-- ═══ Sessions List ═══ -->
        <div class="sessions-list" id="sessionsList">
            <?php if (empty($sessions)): ?>
            <div class="empty-state">
                <div class="empty-state-icon">📭</div>
                <h3>Belum ada session</h3>
                <p>Session akan muncul setelah ada foto yang diupload</p>
            </div>
            <?php else: ?>
            <?php foreach ($sessions as $i => $session): ?>
            <div class="session-card" data-session-id="<?php echo htmlspecialchars($session['id']); ?>" style="animation-delay: <?php echo min($i * 0.05, 0.5); ?>s">
                <div class="session-card-header">
                    <span class="session-id"><?php echo htmlspecialchars($session['id']); ?></span>
                    <div class="session-meta">
                        <span class="badge badge-primary"><?php echo $session['count']; ?> foto</span>
                        <span><?php echo formatDate($session['date']); ?></span>
                    </div>
                </div>

                <div class="session-photos-preview">
                    <?php foreach (array_slice($session['photos'], 0, 6) as $photo): ?>
                    <img src="<?php echo htmlspecialchars($session['path'] . '/' . $photo); ?>" 
                         alt="" class="session-thumb" loading="lazy">
                    <?php endforeach; ?>
                    <?php if ($session['count'] > 6): ?>
                    <div class="session-thumb" style="display:flex;align-items:center;justify-content:center;font-size:13px;font-weight:700;color:var(--gray-500);">
                        +<?php echo $session['count'] - 6; ?>
                    </div>
                    <?php endif; ?>
                </div>

                <div class="session-card-actions">
                    <button class="btn btn-secondary btn-sm" onclick="openGallery('<?php echo htmlspecialchars($session['id']); ?>')">
                        👁️ Lihat
                    </button>
                    <button class="btn btn-primary btn-sm" onclick="showQRCode('<?php echo htmlspecialchars($session['id']); ?>')">
                        📱 QR Code
                    </button>
                    <button class="btn btn-danger btn-sm" onclick="confirmDelete('<?php echo htmlspecialchars($session['id']); ?>')">
                        🗑️ Hapus
                    </button>
                </div>
            </div>
            <?php endforeach; ?>
            <?php endif; ?>
        </div>
    </main>

    <!-- ═══ QR Code Modal ═══ -->
    <div class="qr-modal-overlay" id="qrModalOverlay">
        <div class="qr-modal">
            <h3>QR Code</h3>
            <div class="qr-session-id" id="qrSessionId"></div>
            <div class="qr-code-container" id="qrCodeContainer"></div>
            <div class="qr-url" id="qrUrl"></div>
            <div class="qr-modal-actions">
                <button class="btn btn-secondary btn-sm" onclick="closeQRModal()">Tutup</button>
                <button class="btn btn-primary btn-sm" onclick="downloadQRCode()">⬇️ Download</button>
            </div>
        </div>
    </div>

    <!-- ═══ Delete Confirm Modal ═══ -->
    <div class="delete-modal-overlay" id="deleteModalOverlay">
        <div class="delete-modal">
            <div class="delete-icon">🗑️</div>
            <h3>Hapus Session?</h3>
            <p>Semua foto di session <strong id="deleteSessionId"></strong> akan dihapus permanen. Aksi ini tidak bisa dibatalkan!</p>
            <div class="delete-modal-actions">
                <button class="btn btn-secondary btn-sm" onclick="closeDeleteModal()">Batal</button>
                <button class="btn btn-danger btn-sm" onclick="executeDelete()">Ya, Hapus!</button>
            </div>
        </div>
    </div>

    <!-- ═══ JavaScript ═══ -->
    <script src="https://cdn.jsdelivr.net/npm/qrcodejs@1.0.0/qrcode.min.js"></script>
    <script src="assets/js/admin.js"></script>
</body>
</html>
