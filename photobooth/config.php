<?php
/**
 * ONE SnaP booth - Configuration
 * ================================
 * Konfigurasi utama aplikasi photobooth
 */

// ─── Admin Settings ───────────────────────────────
define('ADMIN_PASSWORD', 'admin123');      // Ganti password ini!
define('ADMIN_SECRET_KEY', 'onesnapbooth'); // Parameter URL rahasia untuk akses admin
define('SESSION_TIMEOUT', 1800);           // 30 menit dalam detik
define('MAX_LOGIN_ATTEMPTS', 5);           // Maks percobaan login
define('LOCKOUT_DURATION', 900);           // 15 menit lockout dalam detik

// ─── Application Settings ─────────────────────────
define('APP_NAME', 'ONE SnaP booth');
define('BASE_PHOTO_DIR', 'IOT');
define('FRAMES_DIR', 'frames');
define('LOGO_FILE', 'logo_transparant.png');
define('ALLOWED_EXTENSIONS', 'jpg,jpeg,png,gif,webp');

// ─── Session Setup ────────────────────────────────
if (session_status() === PHP_SESSION_NONE) {
    session_start();
}

// ─── Helper Functions ─────────────────────────────

/**
 * Cek apakah admin sudah login
 */
function isAdminLoggedIn() {
    if (!isset($_SESSION['admin_logged_in']) || $_SESSION['admin_logged_in'] !== true) {
        return false;
    }
    // Cek timeout
    if (isset($_SESSION['admin_last_activity'])) {
        if (time() - $_SESSION['admin_last_activity'] > SESSION_TIMEOUT) {
            session_unset();
            session_destroy();
            return false;
        }
        $_SESSION['admin_last_activity'] = time();
    }
    return true;
}

/**
 * Ambil semua session foto
 */
function getAllSessions() {
    $sessions = [];
    $base = BASE_PHOTO_DIR;
    
    if (!is_dir($base)) return $sessions;
    
    $dirs = scandir($base);
    $allowed = explode(',', ALLOWED_EXTENSIONS);
    
    foreach ($dirs as $dir) {
        if ($dir === '.' || $dir === '..') continue;
        $path = $base . '/' . $dir;
        if (!is_dir($path)) continue;
        
        $photos = [];
        $files = scandir($path);
        foreach ($files as $file) {
            $ext = strtolower(pathinfo($file, PATHINFO_EXTENSION));
            if (in_array($ext, $allowed)) {
                $photos[] = $file;
            }
        }
        
        if (count($photos) > 0) {
            $sessions[] = [
                'id' => $dir,
                'path' => $path,
                'photos' => $photos,
                'count' => count($photos),
                'date' => filemtime($path)
            ];
        }
    }
    
    // Urutkan berdasarkan tanggal terbaru
    usort($sessions, function($a, $b) {
        return $b['date'] - $a['date'];
    });
    
    return $sessions;
}

/**
 * Brute force protection
 */
function checkBruteForce() {
    $lockfile = sys_get_temp_dir() . '/photobooth_login_attempts.json';
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
    
    $attempts = [];
    if (file_exists($lockfile)) {
        $attempts = json_decode(file_get_contents($lockfile), true) ?: [];
    }
    
    // Bersihkan attempt yang sudah expired
    $now = time();
    if (isset($attempts[$ip])) {
        $attempts[$ip] = array_filter($attempts[$ip], function($t) use ($now) {
            return ($now - $t) < LOCKOUT_DURATION;
        });
    }
    
    $count = isset($attempts[$ip]) ? count($attempts[$ip]) : 0;
    return $count < MAX_LOGIN_ATTEMPTS;
}

function recordLoginAttempt() {
    $lockfile = sys_get_temp_dir() . '/photobooth_login_attempts.json';
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
    
    $attempts = [];
    if (file_exists($lockfile)) {
        $attempts = json_decode(file_get_contents($lockfile), true) ?: [];
    }
    
    if (!isset($attempts[$ip])) {
        $attempts[$ip] = [];
    }
    $attempts[$ip][] = time();
    
    file_put_contents($lockfile, json_encode($attempts));
}

function clearLoginAttempts() {
    $lockfile = sys_get_temp_dir() . '/photobooth_login_attempts.json';
    $ip = $_SERVER['REMOTE_ADDR'] ?? 'unknown';
    
    $attempts = [];
    if (file_exists($lockfile)) {
        $attempts = json_decode(file_get_contents($lockfile), true) ?: [];
    }
    
    unset($attempts[$ip]);
    file_put_contents($lockfile, json_encode($attempts));
}

/**
 * Generate base URL
 */
function getBaseUrl() {
    $protocol = (!empty($_SERVER['HTTPS']) && $_SERVER['HTTPS'] !== 'off') ? 'https' : 'http';
    $host = $_SERVER['HTTP_HOST'] ?? 'localhost';
    $path = dirname($_SERVER['SCRIPT_NAME']);
    return rtrim($protocol . '://' . $host . $path, '/');
}
?>
