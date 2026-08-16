import sys
import os
import uuid
import time
import queue
import requests
import qrcode
import io
import urllib3
import multiprocessing as mp
import threading
import serial
import serial.tools.list_ports
import numpy as np
import json
import torch
from ultralytics import YOLO

# MENCEKIK PYTORCH AGAR TIDAK MAKAN 100% CPU
torch.set_num_threads(2)

# --- PyQt6 Imports ---
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QLabel, QGraphicsView, QGraphicsScene
from PyQt6.QtMultimedia import QCamera, QMediaCaptureSession, QMediaDevices, QImageCapture, QVideoSink
from PyQt6.QtWidgets import QGraphicsPixmapItem
from PyQt6.QtCore import Qt, QTimer, pyqtSignal, QThread, pyqtSlot, QSizeF, QFileSystemWatcher
from PyQt6.QtNetwork import QUdpSocket, QHostAddress
from PyQt6.QtGui import QImage, QPixmap, QTransform

# --- KONFIGURASI GLOBAL ---
CONFIG_FILE = "config.json"
GLOBAL_CONFIG = {
    "upload_url": "https://photobooth.synchrolabs.site/upload.php",
    "base_url_qr": "https://photobooth.synchrolabs.site/gallery.php?id=",
    "max_photos": 4,
    "qr_timeout": 5
}

def load_global_config():
    try:
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, 'r') as f:
                data = json.load(f)
                GLOBAL_CONFIG.update(data)
                print(f"[CONFIG] Updated dari {CONFIG_FILE}")
    except Exception as e:
        print(f"[CONFIG ERROR] {e}")

load_global_config()

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

CODE_SNAP_INSTANT = "14830184"
CODE_SNAP_TIMER   = "14830180"
CODE_TOGGLE_MIRROR= "14830178"
BAUD_RATE = 9600

# =========================================================================
# AI WORKER (MULTIPROCESSING)
# =========================================================================
def yolo_worker_process(frame_queue, result_queue):
    import queue as q_module

    
    print("[AI Worker] Memulai inisialisasi YOLO...")
    model = YOLO('yolov8n.pt')
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    if device == 'cuda':
        model.to('cuda')
        print("[AI Worker] ✅ GPU CUDA Terdeteksi! YOLO berjalan di VGA.")
    else:
        print("[AI Worker] ⚠️ GPU tidak terdeteksi, YOLO berjalan di CPU (Dibatasi 2 Thread).")
        
    try:
        print("[AI Worker] Melakukan Warmup Model (640x480)...")
        dummy_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        model(dummy_frame, verbose=False)
        print("[AI Worker] Warmup Selesai! AI Siap Tempur.")
    except Exception as e:
        print(f"[AI Worker] Warmup error: {e}")
        
    result_queue.put("READY")

    while True:
        try:
            frame = frame_queue.get(timeout=1.0)
            if frame is None:
                break 
                
            results = model(frame, classes=0, verbose=False, conf=0.5)
            person_detected = any(len(r.boxes) > 0 for r in results)
            
            while not result_queue.empty():
                try: result_queue.get_nowait()
                except q_module.Empty: pass
                
            result_queue.put(person_detected)
            
        except q_module.Empty:
            pass 
        except Exception as e:
            print(f"[AI Worker] Error saat deteksi: {e}")

# =========================================================================
# ARDUINO THREAD (PyQt6 QThread)
# =========================================================================
class ArduinoThread(QThread):
    sys_on_signal = pyqtSignal()
    sys_off_signal = pyqtSignal()
    trigger_signal = pyqtSignal(str)
    
    def __init__(self, port, baud_rate):
        super().__init__()
        self.port = port
        self.baud_rate = baud_rate
        self.arduino = None
        self.running = True

    def connect_arduino(self):
        try:
            self.arduino = serial.Serial(self.port, self.baud_rate, timeout=1)
            time.sleep(2)
        except Exception as e:
            print(f"❌ Gagal konek Arduino di {self.port}: {e}")

    def run(self):
        self.connect_arduino()
        while self.running:
            try:
                if self.arduino and self.arduino.is_open and self.arduino.in_waiting > 0:
                    line = self.arduino.readline().decode('utf-8', errors='ignore').strip()
                    if line == "SYS:ON":
                        self.sys_on_signal.emit()
                    elif line == "SYS:OFF":
                        self.sys_off_signal.emit()
                    elif line.startswith("TRIG:SHOOT"):
                        code = line.split("|")[1]
                        self.trigger_signal.emit(code)
            except serial.SerialException as e:
                print(f"[SERIAL] Koneksi terputus: {e}. Reconnect dalam 5 detik...")
                self.arduino = None
                time.sleep(5)
                self.connect_arduino()
            except Exception:
                pass
            time.sleep(0.05)

    def stop(self):
        self.running = False
        if self.arduino:
            self.arduino.close()

# =========================================================================
# UPLOAD WORKER
# =========================================================================
def continuous_upload_worker(upload_queue):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    MAX_RETRIES = 3
    while True:
        try:
            session_id, fpath = upload_queue.get()
            fname = os.path.basename(fpath)
            uploaded = False
            
            for attempt in range(1, MAX_RETRIES + 1):
                try:
                    with open(fpath, 'rb') as f:
                        payload = {'session_id': session_id}
                        files_data = {'photo': f}
                        
                        target_url = GLOBAL_CONFIG.get("upload_url")
                        
                        resp = requests.post(target_url, data=payload, files=files_data, timeout=20, verify=False, headers=headers)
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
                
            upload_queue.task_done()
        except Exception as e:
            print(f"[ERROR UPLOAD WORKER] {e}")
            time.sleep(1)

# =========================================================================
# OVERLAY WINDOW
# =========================================================================
class OverlayWindow(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.WindowStaysOnTopHint | Qt.WindowType.Tool)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
        
        width = self.parent().screen().size().width()
        height = self.parent().screen().size().height()

        # [Full Screen] QR Dark Background
        self.qr_bg = QLabel(self)
        self.qr_bg.setGeometry(0, 0, width, height)
        self.qr_bg.setStyleSheet("background-color: rgba(0, 0, 0, 180);")
        self.qr_bg.hide()
        
        # [Center] Session Full Text
        self.txt_session_full = QLabel("Batas Foto Maksimal Tercapai!\nSilakan Akhiri Sesi", self)
        self.txt_session_full.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.txt_session_full.setGeometry(0, 0, width, height)
        self.txt_session_full.setStyleSheet("color: white; font-size: 70px; font-weight: bold;")
        self.txt_session_full.hide()
        
        self.dim_overlay = QWidget(self)
        self.dim_overlay.setStyleSheet("background-color: rgba(0, 0, 0, 180);") 
        self.dim_overlay.hide()
        
        self.txt_main_display = QLabel("INISIALISASI SISTEM...\nMohon Tunggu", self)
        self.txt_main_display.setStyleSheet("color: yellow; font-size: 60px; font-weight: bold;")
        self.txt_main_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.txt_status = QLabel("", self)
        self.txt_status.setStyleSheet("color: white; font-size: 35px; font-weight: bold; padding: 20px;")
        self.txt_status.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        
        self.qr_label = QLabel(self)
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.hide()
        
        self.flash_overlay = QWidget(self)
        self.flash_overlay.setStyleSheet("background-color: white;")
        self.flash_overlay.hide()

# =========================================================================
# MAIN APP
# =========================================================================
class NativePhotoboothApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AI Smart Photobooth Pro V4.3 (Web Admin & UDP)")
        self.showFullScreen()
        
        self.sw = self.screen().size().width()
        self.sh = self.screen().size().height()
        
        self.central_widget = QWidget(self)
        self.central_widget.setStyleSheet("background-color: black;")
        self.setCentralWidget(self.central_widget)
        
        self.graphics_view = QGraphicsView(self.central_widget)
        self.graphics_view.setGeometry(0, 0, self.sw, self.sh)
        self.graphics_view.setStyleSheet("background: black; border: none;")
        self.graphics_view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphics_view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.graphics_view.hide()
        
        self.scene = QGraphicsScene()
        self.scene.setSceneRect(0, 0, self.sw, self.sh)
        self.graphics_view.setScene(self.scene)
        
        self.video_item = QGraphicsPixmapItem()
        self.scene.addItem(self.video_item)
        
        self.overlay = OverlayWindow(self)
        self.overlay.setGeometry(0, 0, self.sw, self.sh)
        self.overlay.dim_overlay.setGeometry(0, 0, self.sw, self.sh)
        self.overlay.txt_main_display.setGeometry(0, 0, self.sw, self.sh)
        self.overlay.txt_status.setGeometry(0, 0, 800, 100)
        self.overlay.qr_label.setGeometry(self.sw//2 - 225, self.sh//2 - 225, 450, 450)
        self.overlay.flash_overlay.setGeometry(0, 0, self.sw, self.sh)
        self.overlay.show()

        self.mirror_mode = True
        
        self.sys_active = False       
        self.session_id = None
        self.output_folder = "hasil_foto"
        self.session_path = ""
        self.photo_counter = 0
        self.qr_session_active = False 
        
        self.qr_start_time = 0
        self.person_seen = False
        self.last_seen_time = 0

        self.timer_running = False
        self.timer_start = 0
        self.last_trigger_time = 0  
        self.debounce_interval = 1.2 
        
        self.yolo_frame_counter = 0      
        self.yolo_skip_interval = 5      
        self.last_person_detected = False
        
        self.yolo_frame_queue = mp.Queue(maxsize=1)
        self.yolo_result_queue = mp.Queue(maxsize=1)
        self.yolo_process = mp.Process(target=yolo_worker_process, args=(self.yolo_frame_queue, self.yolo_result_queue), daemon=True)
        self.yolo_process.start()

        self.upload_queue = queue.Queue()
        threading.Thread(target=continuous_upload_worker, args=(self.upload_queue,), daemon=True).start()

        # --- FITUR BARU: AUTO-RELOAD CONFIG DARI FILE ---
        self.config_watcher = QFileSystemWatcher([CONFIG_FILE])
        self.config_watcher.fileChanged.connect(self.reload_config_slot)
        
        # --- FITUR BARU: UDP REMOTE LISTENER UNTUK WEB ADMIN ---
        self.udp_server = QUdpSocket(self)
        self.udp_server.bind(QHostAddress.SpecialAddress.LocalHost, 9999)
        self.udp_server.readyRead.connect(self.process_udp_datagrams)

        QApplication.processEvents() 
        QTimer.singleShot(500, self.init_ai)

    @pyqtSlot(str)
    def reload_config_slot(self, path):
        print("Mendeteksi perubahan file config...")
        # Kasih delay dikit biar nggak berebut file sama Flask
        QTimer.singleShot(100, load_global_config)

    @pyqtSlot()
    def process_udp_datagrams(self):
        while self.udp_server.hasPendingDatagrams():
            datagram, host, port = self.udp_server.readDatagram(self.udp_server.pendingDatagramSize())
            cmd = datagram.decode('utf-8').strip()
            print(f"📡 [REMOTE UDP] Perintah dari Web Admin: {cmd}")
            
            if cmd == "SYS:ON":
                self.start_new_session()
            elif cmd == "SYS:OFF":
                self.end_session_logic()
            elif cmd.startswith("TRIG:SHOOT"):
                parts = cmd.split("|")
                code = parts[1] if len(parts) > 1 else CODE_SNAP_TIMER
                self.handle_trigger(code)

    def init_ai(self):
        self.overlay.txt_main_display.setText("MENYALAKAN MESIN AI...")
        QApplication.processEvents()
        self.ai_poll_timer = QTimer()
        self.ai_poll_timer.timeout.connect(self.check_ai_ready)
        self.ai_poll_timer.start(100)

    def check_ai_ready(self):
        try:
            msg = self.yolo_result_queue.get_nowait()
            if msg == "READY":
                self.ai_poll_timer.stop()
                self.init_camera()
        except queue.Empty:
            pass

    def init_camera(self):
        self.overlay.txt_main_display.setText("MEMUAT KAMERA...")
        QApplication.processEvents()
        
        cameras = QMediaDevices.videoInputs()
        if not cameras:
            self.overlay.txt_main_display.setText("[ERROR]\nKAMERA TIDAK TERDETEKSI!")
            self.overlay.txt_main_display.setStyleSheet("color: red; font-size: 60px; font-weight: bold;")
        else:
            self.camera = QCamera(cameras[0])
            self.capture_session = QMediaCaptureSession()
            self.capture_session.setCamera(self.camera)
            
            self.video_sink = QVideoSink()
            self.capture_session.setVideoOutput(self.video_sink)
            self.video_sink.videoFrameChanged.connect(self.process_video_frame)
            
            self.image_capture = QImageCapture()
            self.capture_session.setImageCapture(self.image_capture)
            self.image_capture.imageCaptured.connect(self.on_image_captured)
            
            self.camera.start()
            
        QTimer.singleShot(1000, self.init_arduino)

    def init_arduino(self):
        self.overlay.txt_main_display.setText("MENDETEKSI ARDUINO...")
        QApplication.processEvents()
        
        port = self.auto_detect_serial()
        self.arduino_thread = ArduinoThread(port, BAUD_RATE)
        self.arduino_thread.sys_on_signal.connect(self.start_new_session)
        self.arduino_thread.sys_off_signal.connect(self.end_session_logic)
        self.arduino_thread.trigger_signal.connect(self.handle_trigger)
        self.arduino_thread.start()
        
        self.overlay.txt_main_display.setText("READY\nSILAKAN AMBIL REMOTE")
        self.overlay.txt_main_display.setStyleSheet("color: white; font-size: 60px; font-weight: bold;")
        
        self.main_timer = QTimer()
        self.main_timer.timeout.connect(self.main_loop)
        self.main_timer.start(100)

    def auto_detect_serial(self):
        ports = serial.tools.list_ports.comports()
        for port in ports:
            manufacturer = getattr(port, 'manufacturer', '') or ''
            desc = (str(port.description) + " " + manufacturer).lower()
            if any(keyword in desc for keyword in ['arduino', 'ch340', 'cp210', 'ftdi', 'usb serial']):
                print(f"✅ Arduino terdeteksi di: {port.device}")
                return port.device
        print("⚠️ Arduino tidak terdeteksi, mencoba port default COM5")
        return 'COM5'

    @pyqtSlot()
    def start_new_session(self):
        if self.sys_active: return
        self.sys_active = True
        self.qr_session_active = False 
        self.session_id = str(uuid.uuid4())[:8].upper()
        self.photo_counter = 0
        self.session_path = os.path.join(self.output_folder, self.session_id)
        
        if not os.path.exists(self.session_path):
            os.makedirs(self.session_path)
            
        self.graphics_view.show() 
        self.overlay.dim_overlay.hide() 
        self.overlay.txt_main_display.setText("")
        self.overlay.txt_status.setText(f"SESSION: {self.session_id}")
        self.overlay.qr_label.hide()
        self.overlay.qr_bg.hide()
        self.overlay.txt_session_full.hide()
        print(f"🟢 Sesi Dimulai: {self.session_id}")

    @pyqtSlot()
    def end_session_logic(self):
        if not self.sys_active: return
        self.sys_active = False
        self.qr_session_active = True 
        
        self.qr_start_time = time.time()
        self.person_seen = False
        self.last_seen_time = 0
        
        self.overlay.txt_session_full.hide()
        self.overlay.qr_bg.show()
        
        qr_url = f"{GLOBAL_CONFIG.get('base_url_qr')}{self.session_id}"
        self.generate_qr_code(qr_url)

    @pyqtSlot(str)
    def handle_trigger(self, code):
        if not self.sys_active: return
        
        current_time = time.time()
        if current_time - self.last_trigger_time < self.debounce_interval:
            return
        self.last_trigger_time = current_time
        
        if self.photo_counter >= GLOBAL_CONFIG["max_photos"]:
            self.overlay.qr_bg.show()
            self.overlay.txt_session_full.show()
            self.overlay.txt_status.setText("SESI PENUH!")
            return
            
        if code == CODE_SNAP_INSTANT:
            self.take_photo()
        elif code == CODE_SNAP_TIMER:
            if not self.timer_running:
                self.timer_running = True
                self.timer_start = time.time()
                self.countdown_timer = QTimer()
                self.countdown_timer.timeout.connect(self.update_countdown)
                self.countdown_timer.start(100)
        elif code == CODE_TOGGLE_MIRROR:
            self.mirror_mode = not self.mirror_mode
            status = "MIRROR: ON" if self.mirror_mode else "MIRROR: OFF"
            self.overlay.txt_status.setText(status)

    def update_countdown(self):
        elapsed = time.time() - self.timer_start
        remaining = 3 - int(elapsed)
        if remaining > 0:
            self.overlay.txt_main_display.setText(str(remaining))
            self.overlay.txt_main_display.setStyleSheet("color: white; font-size: 300px; font-weight: bold;")
            self.overlay.txt_main_display.show()
        else:
            self.overlay.txt_main_display.setText("")
            self.overlay.txt_main_display.hide()
            self.countdown_timer.stop()
            self.timer_running = False
            self.take_photo()

    def take_photo(self):
        import winsound
        winsound.Beep(800, 100)
        
        self.overlay.flash_overlay.show()
        QTimer.singleShot(150, self.overlay.flash_overlay.hide)
        
        self.photo_counter += 1
        
        if hasattr(self, 'image_capture'):
            self.image_capture.capture()
            self.overlay.txt_status.setText(f"FOTO #{self.photo_counter} MENGAMBIL...")
        else:
            self.overlay.txt_status.setText("ERROR: KAMERA OFF!")
            
        if self.photo_counter >= GLOBAL_CONFIG.get("max_photos", 4):
            self.overlay.txt_main_display.hide()
            self.overlay.qr_bg.show()
            self.overlay.txt_session_full.show()
            self.overlay.txt_status.setText("SESI PENUH!")

    @pyqtSlot(int, QImage)
    def on_image_captured(self, id, image):
        save_path = os.path.abspath(os.path.join(self.session_path, f"foto_{self.photo_counter}.jpg"))
        
        if self.mirror_mode:
            image = image.mirrored(horizontal=True, vertical=False)
            
        image.save(save_path, "JPEG", 100)
        self.overlay.txt_status.setText(f"FOTO #{self.photo_counter} SAVED & UPLOADING...")
        self.upload_queue.put((self.session_id, save_path))

    def generate_qr_code(self, data):
        qr = qrcode.QRCode(box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white").resize((450, 450))
        
        import io
        byte_stream = io.BytesIO()
        img_qr.save(byte_stream, format="PNG")
        qpixmap = QPixmap()
        qpixmap.loadFromData(byte_stream.getvalue())
        self.overlay.qr_label.setPixmap(qpixmap)
        self.overlay.qr_label.show()

    @pyqtSlot("QVideoFrame")
    def process_video_frame(self, frame):
        if not frame.isValid():
            return
            
        image = frame.toImage()
        
        # Mirror image for display if active
        if self.mirror_mode:
            display_image = image.mirrored(horizontal=True, vertical=False)
        else:
            display_image = image
            
        self.video_item.setPixmap(QPixmap.fromImage(display_image).scaled(self.sw, self.sh, Qt.AspectRatioMode.IgnoreAspectRatio))
        
        if self.qr_session_active and self.yolo_frame_queue.empty():
            self.yolo_frame_counter += 1
            if self.yolo_frame_counter >= self.yolo_skip_interval:
                self.yolo_frame_counter = 0
                
                # Gunakan gambar asli (belum di-mirror) untuk diproses AI
                yolo_image = image.scaled(640, 480, Qt.AspectRatioMode.IgnoreAspectRatio)
                yolo_image = yolo_image.convertToFormat(QImage.Format.Format_RGB32)
                
                ptr = yolo_image.bits()
                ptr.setsize(yolo_image.sizeInBytes())
                
                arr = np.array(ptr).reshape((yolo_image.height(), yolo_image.width(), 4))
                arr_rgb = arr[..., 0:3].copy()
                
                try:
                    self.yolo_frame_queue.put_nowait(arr_rgb)
                except queue.Full:
                    pass

    def main_loop(self):
        if not self.sys_active and self.qr_session_active:
            self.overlay.dim_overlay.show()
            
            try:
                while not self.yolo_result_queue.empty():
                    res = self.yolo_result_queue.get_nowait()
                    if isinstance(res, bool):
                        self.last_person_detected = res
            except queue.Empty:
                pass
                
            if self.last_person_detected:
                self.person_seen = True
                self.last_seen_time = time.time()
                
            if self.person_seen:
                if time.time() - self.last_seen_time > 1.0:
                    self.qr_session_active = False
                    self.photo_counter = 0  # Reset for standby
                    self.overlay.qr_label.hide()
                    self.overlay.qr_bg.hide()
                    self.overlay.txt_session_full.hide()
                else:
                    self.overlay.txt_status.setText("QR ON")
                    self.overlay.txt_status.setStyleSheet("color: lime; font-size: 35px; font-weight: bold; padding: 20px;")
            else:
                elapsed_qr = time.time() - self.qr_start_time
                timeout_limit = GLOBAL_CONFIG.get("qr_timeout", 5)
                
                if elapsed_qr < timeout_limit:
                    countdown_val = timeout_limit - int(elapsed_qr)
                    self.overlay.txt_status.setText(f"TUTUP DALAM {countdown_val} DETIK")
                    self.overlay.txt_status.setStyleSheet("color: yellow; font-size: 35px; font-weight: bold; padding: 20px;")
                else:
                    self.qr_session_active = False
                    self.photo_counter = 0  # Reset for standby
                    self.overlay.qr_label.hide()
                    self.overlay.qr_bg.hide()
                    self.overlay.txt_session_full.hide()

        # Mode IDLE (Standby, nunggu sesi dimulai)
        if not self.sys_active and not self.qr_session_active:
            self.graphics_view.hide()
            self.overlay.dim_overlay.hide()
            self.overlay.txt_status.setText("")
            
            # Jika sudah mencapai batas foto (sesi belum ditutup), jangan tampilkan "READY"
            if self.photo_counter >= GLOBAL_CONFIG.get("max_photos", 4):
                self.overlay.txt_main_display.hide()
            else:
                self.overlay.txt_main_display.setText("READY\nSILAKAN AMBIL REMOTE")
                self.overlay.txt_main_display.setStyleSheet("color: white; font-size: 60px; font-weight: bold;")
                self.overlay.txt_main_display.show()
                
        # Saat sistem aktif, sembunyikan tulisan READY
        if self.sys_active:
            if self.photo_counter >= GLOBAL_CONFIG.get("max_photos", 4):
                self.overlay.txt_main_display.hide()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()

if __name__ == "__main__":
    mp.freeze_support()
    app = QApplication(sys.argv)
    window = NativePhotoboothApp()
    sys.exit(app.exec())
