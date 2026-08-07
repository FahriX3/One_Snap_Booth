@echo off
:: ==========================================
:: ONESNAP PHOTOBOOTH - KIOSK FIREWALL SETUP
:: ==========================================
:: Script ini berfungsi untuk mengizinkan Python
:: melewati Windows Firewall secara otomatis 
:: agar tidak muncul popup perizinan saat Kiosk Mode.

:: Cek Hak Akses Administrator
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Menjalankan sebagai Administrator...
) else (
    echo [ERROR] GAGAL! Mohon jalankan file ini dengan cara:
    echo Klik Kanan -^> Run as Administrator
    pause
    exit /b
)

echo.
echo ========================================================
echo MENGIZINKAN PYTHON DI WINDOWS FIREWALL
echo ========================================================
echo.

:: Menambahkan rule masuk (Inbound) untuk Python agar mDNS dan Web Server bisa diakses dari HP
netsh advfirewall firewall add rule name="Allow Python OneSnap Inbound" dir=in action=allow program="C:\Users\fahri\AppData\Local\Programs\Python\Python311\python.exe" enable=yes profile=any

:: Menambahkan rule keluar (Outbound) untuk fitur Upload Foto ke Internet
netsh advfirewall firewall add rule name="Allow Python OneSnap Outbound" dir=out action=allow program="C:\Users\fahri\AppData\Local\Programs\Python\Python311\python.exe" enable=yes profile=any

echo.
echo ========================================================
echo SELESAI! Firewall sudah dijebol secara legal.
echo Sekarang mesin siap digunakan tanpa popup perizinan!
echo ========================================================
pause
