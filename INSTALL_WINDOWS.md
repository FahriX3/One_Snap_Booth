# 🪟 Panduan Instalasi Photobooth IOT (Windows Edition)

## 1. Download & Install Python
Versi Python yang paling stabil dan minim error untuk *OpenCV* dan *YOLO AI* di Windows saat ini adalah **Python 3.10** atau **Python 3.11**.

1. Buka browser dan pergi ke situs resmi Python:
   👉 **[Download Python 3.11](https://www.python.org/downloads/release/python-3119/)**
2. Scroll ke bagian paling bawah (tabel "Files") dan klik **Windows installer (64-bit)**.
3. Setelah didownload, buka file installernya.
4. ⚠️ **SUPER PENTING SAAT INSTALL:** 
   Di halaman pertama installer, **centang kotak tulisan "Add Python 3.11 to PATH"** yang ada di paling bawah sebelum klik *Install Now*. (Kalau ini lupa dicentang, perintah `pip` dan `python` nggak akan bisa jalan di terminal).

## 2. Buka Terminal (Command Prompt)
1. Buka folder `11IOT` kamu (tempat ada file `main_system2.py`).
2. Klik *address bar* (jalur folder) di bagian atas Windows Explorer, hapus semua tulisannya, lalu ketik `cmd` dan tekan Enter.
3. Jendela hitam (Command Prompt) akan terbuka persis di folder `11IOT`.

## 3. Install Library
Di Command Prompt yang baru terbuka, ketik atau copy-paste perintah ini lalu tekan Enter:

```cmd
pip install opencv-python pillow pyserial requests ultralytics qrcode[pil]
```
Tunggu sampai proses download selesai 100% dan muncul tulisan *Successfully installed...*

## 4. Pastikan Colokan Hardware Siap
1. **Colok Kamera Profesional / Webcam** ke USB laptop.
2. **Colok Kabel Arduino** ke USB laptop.
3. *Catatan:* Kalau Arduino kamu pakai chip bajakan (CH340) dan belum pernah dicolok ke laptop ini sebelumnya, kamu mungkin butuh download dan install **Driver CH340 Windows** agar Arduino-nya terdeteksi.

## 5. Cara Menjalankan Photobooth
Di Command Prompt yang sama, jalankan perintah:

```cmd
python main_system2.py
```

Sistem akan otomatis mencari port Arduino, mendeteksi kamera, dan layar akan berubah menjadi Full Screen (Hitam Standby).
- Untuk keluar dari mode Full Screen: Tekan tombol **ESC** di keyboard.
- Untuk menutup aplikasi: Tutup jendela kameranya (tanda silang) atau tekan `Ctrl + C` di Command Prompt.
