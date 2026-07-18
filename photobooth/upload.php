<?php
/**
 * Program Penerima Foto Photobooth IOT
 * Lokasi: /media/lapo/b6832911-d196-4e0f-bbcb-18b8ea9a9e13/photobooth/upload.php
 */

// Tentukan folder utama untuk menampung hasil kiriman
$base_dir = "IOT/"; 

// Cek apakah ada kiriman data POST
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    
    // 1. Ambil ID Session (Nama folder yang dikirim Python)
    $session_id = isset($_POST['session_id']) ? preg_replace('/[^a-zA-Z0-9_-]/', '', $_POST['session_id']) : 'unknown_session';
    
    // 2. Tentukan path folder tujuan
    $target_folder = $base_dir . $session_id . "/";

    // 3. Buat folder session jika belum ada
    if (!file_exists($target_folder)) {
        if (!mkdir($target_folder, 0777, true)) {
            die("Gagal membuat folder di server!");
        }
    }

    // 4. Proses File Foto yang dikirim
    if (isset($_FILES['photo'])) {
        $file_name = basename($_FILES['photo']['name']);
        $save_path = $target_folder . $file_name;

        // Pindahkan file dari memori sementara ke folder IOT
        if (move_uploaded_file($_FILES['photo']['tmp_name'], $save_path)) {
            echo "Berhasil! File $file_name disimpan di folder $session_id";
        } else {
            http_response_code(500);
            echo "Error: Gagal memindahkan file ke direktori tujuan.";
        }
    } else {
        echo "Error: Tidak ada file 'photo' yang diterima.";
    }

} else {
    // Tampilan jika diakses via browser biasa
    echo "<h2>Server Photobooth IOT: READY</h2>";
    echo "Status Folder IOT: " . (is_writable($base_dir) ? "Bisa Ditulis (OK)" : "Terkunci (Error Permission)");
}
?>
