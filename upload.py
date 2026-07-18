import os
import requests

def upload_session_folder(session_id):
    # --- KONFIGURASI ---
    # IP Ubuntu lo dengan port Docker 8082 sesuai docker-compose.yml
    url = "http://192.168.100.55:8082/upload.php" 
    
    # Path folder hasil_foto di laptop lo
    local_base_path = "hasil_foto"
    target_path = os.path.join(local_base_path, session_id)

    # 1. Cek keberadaan folder lokal
    if not os.path.exists(target_path):
        print(f"[ERROR] Folder lokal '{session_id}' tidak ditemukan di {local_base_path}!")
        return

    files_to_upload = [f for f in os.listdir(target_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if not files_to_upload:
        print(f"[WARN] Tidak ada file gambar di dalam folder {session_id}.")
        return

    print(f"--- MEMULAI UPLOAD SESSION: {session_id} ---")
    print(f"Total file: {len(files_to_upload)}")

    success_count = 0
    fail_count = 0

    # 2. Iterasi file
    for filename in files_to_upload:
        file_path = os.path.join(target_path, filename)
        
        with open(file_path, 'rb') as f:
            payload = {'session_id': session_id}
            files = {'photo': f}
            
            try:
                # Kita set timeout 10 detik biar gak nunggu kelamaan kalau server down
                r = requests.post(url, data=payload, files=files, timeout=10)
                
                # Cek HTTP Status Code (200 berarti OK secara jaringan)
                if r.status_code == 200:
                    # Cek isi balasan dari upload.php
                    if "Berhasil" in r.text:
                        print(f"[OK] {filename} -> {r.text}")
                        success_count += 1
                    else:
                        print(f"[FAILED] {filename} -> Server error: {r.text}")
                        fail_count += 1
                else:
                    print(f"[FAILED] {filename} -> HTTP Error {r.status_code}")
                    fail_count += 1
                    
            except requests.exceptions.ConnectionError:
                print(f"[CRITICAL] Gagal konek ke server! Pastikan Docker di {url} aktif.")
                break # Stop semua proses kalau koneksi mati
            except Exception as e:
                print(f"[ERROR] {filename} -> {str(e)}")
                fail_count += 1

    # 3. Laporan Akhir
    print("\n--- RINGKASAN UPLOAD ---")
    print(f"Berhasil: {success_count}")
    print(f"Gagal   : {fail_count}")
    print(f"Status  : {'SEMUA TERKIRIM' if fail_count == 0 else 'ADA YANG GAGAL'}")
    print("------------------------\n")

# --- TEST JALANKAN ---
# Ganti dengan folder ID yang mau lo tes kirim
upload_session_folder("78852D9B")