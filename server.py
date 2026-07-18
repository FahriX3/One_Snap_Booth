import serial
import time
import sys

# --- KONFIGURASI ---
SERIAL_PORT = 'COM5'  # Ganti dengan PORT Arduino kamu (cek Device Manager)
BAUD_RATE = 9600

try:
    # Membuka koneksi ke Arduino
    arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2) # Wajib jeda 2 detik saat pertama konek (Arduino auto-restart)
    print(f"✅ Terhubung ke Arduino di {SERIAL_PORT}")

except Exception as e:
    print(f"❌ Gagal konek ke Arduino: {e}")
    sys.exit()

# Variabel Status
system_active = False

def handle_trigger(remote_code):
    print(f"📸 CEKREK! Trigger diterima dari remote code: {remote_code}")
    # Nanti di sini tempat kamu manggil fungsi YOLO / Countdown Kamera

print("--- MONITORING PHOTOBOOTH DIMULAI ---")

while True:
    try:
        # Baca data dari serial (jika ada)
        if arduino.in_waiting > 0:
            # Baca baris, hapus spasi/enter, ubah ke string
            line = arduino.readline().decode('utf-8', errors='ignore').strip()
            
            # --- LOGIKA PARSING DATA ---
            
            # 1. Cek Status Sistem
            if line == "SYS:ON":
                system_active = True
                print("🟢 STATUS: SYSTEM ACTIVE (Remote Dipegang User)")
            
            elif line == "SYS:OFF":
                system_active = False
                print("🔴 STATUS: STANDBY (Remote di Holder)")

            # 2. Cek Trigger Kamera
            elif line.startswith("TRIG:SHOOT"):
                if system_active:
                    # Data formatnya: TRIG:SHOOT|123456
                    try:
                        # Ambil kode angka di belakang tanda |
                        code = line.split("|")[1] 
                        handle_trigger(code)
                    except:
                        handle_trigger("Unknown")
                else:
                    print("⚠️ Trigger diabaikan (Sistem sedang Standby)")

    except KeyboardInterrupt:
        print("\nKeluar program...")
        arduino.close()
        break
    except Exception as e:
        print(f"Error: {e}")