import tkinter as tk
from PIL import Image, ImageTk
import cv2
import os
import uuid
import winsound
import serial
import serial.tools.list_ports
import threading
import time
import requests
import qrcode
import urllib3
import queue
from ultralytics import YOLO

# --- KONFIGURASI GLOBAL ---
BAUD_RATE = 9600
# Pastikan URL ini sesuai dengan URL Tunnel kamu jika online, atau IP lokal jika offline
UPLOAD_URL = "https://booth.404zone.web.id/upload.php"
BASE_URL_QR = "https://booth.404zone.web.id/gallery.php?id="

# Matikan peringatan SSL insecure agar terminal bersih
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Kode Remote
CODE_SNAP_INSTANT = "14830184"
CODE_SNAP_TIMER   = "14830180"
CODE_TOGGLE_MIRROR= "14830178"

def auto_detect_serial():
    """Auto-detect Arduino serial port di Windows."""
    ports = serial.tools.list_ports.comports()
    for port in ports:
        manufacturer = getattr(port, 'manufacturer', '') or ''
        desc = (str(port.description) + " " + manufacturer).lower()
        # Deteksi otomatis berdasarkan nama device/chipset
        if any(keyword in desc for keyword in ['arduino', 'ch340', 'cp210', 'ftdi', 'usb serial']):
            print(f"✅ Arduino terdeteksi di: {port.device} ({port.description})")
            return port.device
    
    # Fallback jika tidak terdeteksi
    print("⚠️ Arduino tidak terdeteksi, mencoba port default COM5")
    return 'COM5'

class SmartPhotobooth:
    def __init__(self, window):
        self.window = window
        self.window.title("AI Smart Photobooth Pro V3.1")
        
        self.window.attributes("-fullscreen", True)
        self.window.configure(bg="black")
        self.window.bind("<Escape>", lambda e: self.window.attributes("-fullscreen", False))
        
        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()

        self.canvas = tk.Canvas(window, width=self.screen_width, height=self.screen_height, 
                                bg="black", highlightthickness=0)
        self.canvas.pack()

        # LAYER UI
        self.image_item = self.canvas.create_image(0, 0, anchor="nw")
        self.qr_image_item = None
        self.txt_status = self.canvas.create_text(50, 50, text="", 
                                                  fill="white", font=("Arial", 25, "bold"), anchor="nw")
        
        # Countdown & Standby Text
        self.txt_main_display = self.canvas.create_text(self.screen_width//2, self.screen_height//2, 
                                                        text="", fill="white", font=("Arial", 300, "bold"), justify="center")
                                                        
        # STATE
        self.sys_active = False       
        self.session_id = None
        self.output_folder = "hasil_foto"
        self.session_path = ""
        self.photo_counter = 0
        self.qr_session_active = False 
        self.mirror_mode = True
        
        self.qr_start_time = 0
        self.person_seen = False
        self.last_seen_time = 0

        self.is_flashing = False
        self.timer_running = False
        self.timer_start = 0
        self.last_trigger_time = 0  
        self.debounce_interval = 1.2 
        
        # OPTIMASI: Threading YOLO agar GUI tidak Freeze (Penting)
        self.yolo_frame_counter = 0      
        self.yolo_skip_interval = 5      
        self.last_person_detected = False 
        self.yolo_is_running = False

        # Persiapkan variabel sebelum loading
        self.cap = None
        self.model = None
        self.arduino = None
        self.serial_port = None
        
        # Kamera Threading
        self.camera_running = False
        self.current_frame = None
        self.display_frame = None
        self.ret = False
        
        # Antrean Upload Real-time
        self.upload_queue = queue.Queue()
        threading.Thread(target=self._continuous_upload_worker, daemon=True).start()

        # Tampilkan layar loading awal
        self.canvas.itemconfig(self.txt_main_display, 
                               text="INISIALISASI SISTEM...\nMohon Tunggu", 
                               font=("Arial", 60, "bold"), fill="yellow")
                               
        # Jalankan proses berat di background thread
        threading.Thread(target=self.init_system_background, daemon=True).start()

    def camera_read_thread(self):
        """Thread khusus untuk membaca kamera non-stop agar UI tidak lag"""
        while self.camera_running:
            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    if self.mirror_mode:
                        frame = cv2.flip(frame, 1)
                    self.current_frame = frame.copy()
                    
                    # Pindahkan beban berat (resize & konversi warna) ke thread ini!
                    frame_resized = cv2.resize(frame, (self.screen_width, self.screen_height))
                    self.display_frame = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                    self.ret = ret
            else:
                time.sleep(0.01)

    def init_system_background(self):
        try:
            # 1. Load Kamera
            self.window.after(0, lambda: self.canvas.itemconfig(self.txt_main_display, text="MEMUAT KAMERA..."))
            # Menggunakan CAP_MSMF (Media Foundation) yang merupakan API native Windows.
            # Ini adalah API yang persis sama digunakan oleh aplikasi "Kamera Bawaan Windows".
            # Sebelumnya pakai DSHOW yang gagal negosiasi MJPG dan jatuh ke YUY2 (mentok 4-5 FPS).
            self.cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
            if not self.cap.isOpened():
                self.window.after(0, lambda: self.canvas.itemconfig(self.txt_main_display, text="[ERROR]\nKAMERA TIDAK TERDETEKSI!", fill="red"))
                return # Berhenti total karena kamera krusial
                
            # Urutan yang benar untuk MSMF
            self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
            self.cap.set(cv2.CAP_PROP_FPS, 30)
            
            # Start Camera Thread
            self.camera_running = True
            threading.Thread(target=self.camera_read_thread, daemon=True).start()
            
            # Tunggu frame pertama agar tidak crash
            while not self.ret:
                time.sleep(0.1)
                
            time.sleep(0.5) # Jeda visual tambahan
            
            # 2. Load Arduino
            self.window.after(0, lambda: self.canvas.itemconfig(self.txt_main_display, text="MENDETEKSI ARDUINO..."))
            self.serial_port = auto_detect_serial()
            self.connect_arduino()
            if self.arduino is None or not self.arduino.is_open:
                # Munculin peringatan aja, tapi tetap lanjut
                self.window.after(0, lambda: self.canvas.itemconfig(self.txt_status, text="⚠️ Arduino Tidak Konek!", fill="orange"))
                time.sleep(2) # Beri waktu baca
                
            # 3. Load YOLO
            self.window.after(0, lambda: self.canvas.itemconfig(self.txt_main_display, text="MEMUAT AI YOLO..."))
            self.model = YOLO('yolov8n.pt')
            
            # SELESAI -> Masuk mode standby
            self.window.after(0, self.finish_initialization)
            
        except Exception as e:
            self.window.after(0, lambda: self.canvas.itemconfig(self.txt_main_display, text=f"[FATAL ERROR]\n{e}", fill="red"))
            
    def finish_initialization(self):
        # Mulai listener remot
        self.serial_thread = threading.Thread(target=self.serial_monitor, daemon=True)
        self.serial_thread.start()
        
        # Mulai loop kamera
        self.update_loop()

    def connect_arduino(self):
        try:
            self.arduino = serial.Serial(self.serial_port, BAUD_RATE, timeout=1)
            time.sleep(2)
        except Exception as e:
            print(f"❌ Gagal konek Arduino di {self.serial_port}: {e}")

    # --- LOGIKA START SESI ---
    def start_new_session(self):
        if self.sys_active: return
        
        self.sys_active = True
        self.qr_session_active = False 
        self.session_id = str(uuid.uuid4())[:8].upper()
        self.photo_counter = 0
        self.session_path = os.path.join(self.output_folder, self.session_id)
        
        if not os.path.exists(self.session_path):
            os.makedirs(self.session_path)
            
        self.canvas.itemconfig(self.txt_main_display, text="", font=("Arial", 300, "bold"), fill="cyan")
        self.canvas.itemconfig(self.txt_status, text=f"SESSION: {self.session_id}", fill="white")
        
        if self.qr_image_item:
            self.canvas.delete(self.qr_image_item)
            self.qr_image_item = None

        print(f"🟢 Sesi Dimulai: {self.session_id}")

    def end_session_logic(self):
        if not self.sys_active: return
        self.sys_active = False
        self.qr_session_active = True 
        
        self.qr_start_time = time.time()
        self.person_seen = False
        self.last_seen_time = 0
        
        qr_url = f"{BASE_URL_QR}{self.session_id}"
        self.generate_qr_code(qr_url)

    def handle_trigger(self, code):
        current_time = time.time()
        if current_time - self.last_trigger_time < self.debounce_interval:
            return

        self.last_trigger_time = current_time
        
        if code == CODE_SNAP_INSTANT:
            self.take_photo()
        elif code == CODE_SNAP_TIMER:
            if not self.timer_running:
                self.timer_running = True
                self.timer_start = time.time()
        elif code == CODE_TOGGLE_MIRROR:
            self.mirror_mode = not self.mirror_mode
            status = "MIRROR: ON" if self.mirror_mode else "MIRROR: OFF"
            self.canvas.itemconfig(self.txt_status, text=status, fill="lime")

    def take_photo(self):
        self.is_flashing = True
        winsound.Beep(800, 100)
        if self.ret and self.current_frame is not None:
            # Ambil frame dari buffer memori, bukan blokir cap.read()
            frame = self.current_frame.copy()
            # mirror_mode sudah diterapkan di camera_read_thread
            self.photo_counter += 1
            save_path = os.path.join(self.session_path, f"foto_{self.photo_counter}.jpg")
            cv2.imwrite(save_path, frame)
            
            # Masukkan ke antrean upload secara real-time
            self.upload_queue.put((self.session_id, save_path))
            self.canvas.itemconfig(self.txt_status, text=f"FOTO #{self.photo_counter} SAVED & UPLOADING...", fill="white")

    def generate_qr_code(self, data):
        qr = qrcode.QRCode(box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white").resize((450, 450))
        self.qr_img_tk = ImageTk.PhotoImage(img_qr)

    def _continuous_upload_worker(self):
        """Worker background yang selalu siaga meng-upload foto satu per satu dari antrean."""
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        MAX_RETRIES = 3
        while True:
            try:
                session_id, fpath = self.upload_queue.get()
                fname = os.path.basename(fpath)
                uploaded = False
                
                for attempt in range(1, MAX_RETRIES + 1):
                    try:
                        with open(fpath, 'rb') as f:
                            payload = {'session_id': session_id}
                            files_data = {'photo': f}
                            
                            resp = requests.post(
                                UPLOAD_URL, 
                                data=payload, 
                                files=files_data, 
                                timeout=20, 
                                verify=False, 
                                headers=headers
                            )
                            if resp.status_code == 200:
                                print(f"[UPLOAD OK] {fname}")
                                uploaded = True
                                break
                            else:
                                print(f"[UPLOAD RETRY] {fname} - HTTP {resp.status_code}")
                    except Exception as e:
                        print(f"[UPLOAD RETRY] {fname} - {e}")
                    
                    if attempt < MAX_RETRIES:
                        time.sleep(2 ** attempt)
                        
                if not uploaded:
                    print(f"[UPLOAD GAGAL] {fname} setelah {MAX_RETRIES}x percobaan")
                    
                self.upload_queue.task_done()
            except Exception as e:
                print(f"[ERROR UPLOAD WORKER] {e}")
                time.sleep(1)

    def update_loop(self):
        if self.ret and self.display_frame is not None and self.current_frame is not None:
            frame_rgb = self.display_frame.copy()
            raw_frame = self.current_frame.copy()
            
            if self.sys_active:
                if self.timer_running:
                    elapsed = time.time() - self.timer_start
                    remaining = 3 - int(elapsed)
                    if remaining > 0:
                        self.canvas.itemconfig(self.txt_main_display, text=str(remaining))
                    else:
                        self.canvas.itemconfig(self.txt_main_display, text="")
                        self.timer_running = False
                        self.take_photo()
                
                if self.is_flashing:
                    frame_rgb[:, :] = [255, 255, 255]
                    self.is_flashing = False

                self.img_tk = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
                self.canvas.itemconfig(self.image_item, image=self.img_tk)
                self.canvas.tag_raise(self.txt_status)
                self.canvas.tag_raise(self.txt_main_display)

            else:
                # MODE STANDBY / QR
                if self.qr_session_active:
                    # OPTIMASI: YOLO BACKGROUND THREAD (NON-BLOCKING)
                    self.yolo_frame_counter += 1
                    if self.yolo_frame_counter >= self.yolo_skip_interval and not self.yolo_is_running:
                        self.yolo_frame_counter = 0
                        
                        def run_yolo(frame_to_process):
                            self.yolo_is_running = True
                            try:
                                small_frame = cv2.resize(frame_to_process, (320, 240))
                                results = self.model(small_frame, classes=0, verbose=False, conf=0.5)
                                self.last_person_detected = any(len(r.boxes) > 0 for r in results)
                            except: pass
                            finally:
                                self.yolo_is_running = False

                        threading.Thread(target=run_yolo, args=(raw_frame,), daemon=True).start()
                    
                    # Logika QR Baru
                    if self.last_person_detected:
                        self.person_seen = True
                        self.last_seen_time = time.time()
                    
                    # Selalu tampilkan QR Code selama sesi aktif
                    frame_rgb = cv2.addWeighted(frame_rgb, 0.3, frame_rgb, 0, 0)
                    self.img_tk = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
                    self.canvas.itemconfig(self.image_item, image=self.img_tk)

                    if self.qr_img_tk:
                        if self.qr_image_item is None:
                            self.qr_image_item = self.canvas.create_image(self.screen_width//2, self.screen_height//2, image=self.qr_img_tk)
                        else:
                            self.canvas.itemconfig(self.qr_image_item, image=self.qr_img_tk)
                            self.canvas.tag_raise(self.qr_image_item)
                    
                    # Logika teks dan penutupan QR
                    if self.person_seen:
                        if time.time() - self.last_seen_time > 1.0:
                            # Orang sudah pergi lebih dari 1 detik
                            self.qr_session_active = False
                            if self.qr_image_item:
                                self.canvas.delete(self.qr_image_item)
                                self.qr_image_item = None
                        else:
                            self.canvas.itemconfig(self.txt_status, text="QR ON", fill="lime")
                    else:
                        elapsed_qr = time.time() - self.qr_start_time
                        if elapsed_qr < 5.0:
                            countdown_val = 5 - int(elapsed_qr)
                            self.canvas.itemconfig(self.txt_status, text=f"TUTUP DALAM {countdown_val} DETIK", fill="yellow")
                        else:
                            # 5 detik lewat dan tidak ada orang terdeteksi
                            self.qr_session_active = False
                            if self.qr_image_item:
                                self.canvas.delete(self.qr_image_item)
                                self.qr_image_item = None

                if not self.qr_session_active:
                    # STANDBY HITAM
                    self.canvas.itemconfig(self.image_item, image='') 
                    self.canvas.itemconfig(self.txt_status, text="")
                    self.canvas.itemconfig(self.txt_main_display, 
                                           text="READY\nSILAKAN AMBIL REMOTE", 
                                           font=("Arial", 60, "bold"), fill="white")
                    self.canvas.tag_raise(self.txt_main_display)

        # Ubah ke 1ms agar update UI langsung jalan seketika setelah frame hardware siap
        self.window.after(1, self.update_loop)

    def serial_monitor(self):
        while True:
            try:
                if self.arduino and self.arduino.is_open and self.arduino.in_waiting > 0:
                    line = self.arduino.readline().decode('utf-8', errors='ignore').strip()
                    if line == "SYS:ON":
                        self.window.after(0, self.start_new_session)
                    elif line == "SYS:OFF":
                        self.window.after(0, self.end_session_logic)
                    elif line.startswith("TRIG:SHOOT"):
                        code = line.split("|")[1]
                        if self.sys_active: self.window.after(0, lambda c=code: self.handle_trigger(c))
            except serial.SerialException as e:
                # OPTIMASI: Auto-Reconnect Serial jika kabel goyang (Penting)
                print(f"[SERIAL] Koneksi terputus: {e}. Reconnect dalam 5 detik...")
                self.arduino = None
                time.sleep(5)
                self.connect_arduino()
            except Exception as e:
                pass
            time.sleep(0.05)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartPhotobooth(root)
    root.mainloop()
