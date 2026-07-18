import tkinter as tk
from PIL import Image, ImageTk
import cv2
import os
import uuid
import winsound
import serial
import threading
import time
import requests
import qrcode
from ultralytics import YOLO

# --- KONFIGURASI GLOBAL ---
SERIAL_PORT = 'COM5'      
BAUD_RATE = 9600
UPLOAD_URL = "http://192.168.100.55:8082/upload.php"
BASE_URL_QR = "http://192.168.100.55:8082/gallery.php?id="

# Kode Remote
CODE_SNAP_INSTANT = "14830184"
CODE_SNAP_TIMER   = "14830180"
CODE_TOGGLE_MIRROR= "14830178"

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
        
        # Countdown & Standby Text (Satu objek tapi font dinamis)
        self.txt_main_display = self.canvas.create_text(self.screen_width//2, self.screen_height//2, 
                                                     text="", fill="white", font=("Arial", 300, "bold"), justify="center")

        # STATE
        self.sys_active = False       
        self.session_id = None
        self.output_folder = "hasil_foto"
        self.session_path = ""
        self.photo_counter = 0
        self.qr_session_active = False 
        self.no_person_frames = 0      
        self.mirror_mode = True
        self.cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        self.is_flashing = False
        self.timer_running = False
        self.timer_start = 0
        self.last_trigger_time = 0  
        self.debounce_interval = 1.2 

        print("⏳ Memuat YOLO...")
        self.model = YOLO('yolov8n.pt') 
        print("✅ Ready!")

        self.arduino = None
        self.connect_arduino()
        
        self.serial_thread = threading.Thread(target=self.serial_monitor, daemon=True)
        self.serial_thread.start()

        self.update_loop()

    def connect_arduino(self):
        try:
            self.arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
            time.sleep(2)
        except: pass

    # --- LOGIKA START SESI (DIPERBAIKI) ---
    def start_new_session(self):
        if self.sys_active: return
        
        self.sys_active = True
        self.qr_session_active = False 
        self.session_id = str(uuid.uuid4())[:8].upper()
        self.photo_counter = 0
        self.session_path = os.path.join(self.output_folder, self.session_id)
        
        if not os.path.exists(self.session_path):
            os.makedirs(self.session_path)
            
        # REVISI: Hapus tulisan "READY" & reset font ke ukuran Countdown (300)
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
        self.no_person_frames = 0     
        self.canvas.itemconfig(self.txt_status, text="UPLOADING...", fill="yellow")
        
        qr_url = f"{BASE_URL_QR}{self.session_id}"
        self.generate_qr_code(qr_url)
        threading.Thread(target=self.upload_photos, args=(self.session_id, self.session_path), daemon=True).start()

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
        ret, frame = self.cap.read()
        if ret:
            if self.mirror_mode: frame = cv2.flip(frame, 1)
            self.photo_counter += 1
            save_path = os.path.join(self.session_path, f"foto_{self.photo_counter}.jpg")
            cv2.imwrite(save_path, frame)
            self.canvas.itemconfig(self.txt_status, text=f"FOTO #{self.photo_counter} SAVED", fill="white")

    def generate_qr_code(self, data):
        qr = qrcode.QRCode(box_size=10, border=4)
        qr.add_data(data)
        qr.make(fit=True)
        img_qr = qr.make_image(fill_color="black", back_color="white").resize((450, 450))
        self.qr_img_tk = ImageTk.PhotoImage(img_qr)

    def upload_photos(self, session_id, folder_path):
        files = [f for f in os.listdir(folder_path) if f.endswith('.jpg')]
        for fname in files:
            fpath = os.path.join(folder_path, fname)
            try:
                requests.post(UPLOAD_URL, data={'session_id': session_id}, files={'photo': open(fpath, 'rb')}, timeout=5)
            except: pass

    def update_loop(self):
        ret, frame = self.cap.read()
        if ret:
            if self.sys_active:
                if self.mirror_mode: frame = cv2.flip(frame, 1)

                if self.timer_running:
                    elapsed = time.time() - self.timer_start
                    remaining = 3 - int(elapsed)
                    if remaining > 0:
                        self.canvas.itemconfig(self.txt_main_display, text=str(remaining))
                    else:
                        self.canvas.itemconfig(self.txt_main_display, text="")
                        self.timer_running = False
                        self.take_photo()
                
                frame_resized = cv2.resize(frame, (self.screen_width, self.screen_height))
                frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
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
                    small_frame = cv2.resize(frame, (640, 360))
                    results = self.model(small_frame, classes=0, verbose=False, conf=0.5)
                    person_detected = any(len(r.boxes) > 0 for r in results)
                    
                    if person_detected:
                        self.no_person_frames = 0
                        if self.mirror_mode: frame = cv2.flip(frame, 1)
                        frame_resized = cv2.resize(frame, (self.screen_width, self.screen_height))
                        frame_resized = cv2.addWeighted(frame_resized, 0.3, frame_resized, 0, 0)
                        self.img_tk = ImageTk.PhotoImage(image=Image.fromarray(cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)))
                        self.canvas.itemconfig(self.image_item, image=self.img_tk)

                        if self.qr_img_tk:
                            if self.qr_image_item is None:
                                self.qr_image_item = self.canvas.create_image(self.screen_width//2, self.screen_height//2, image=self.qr_img_tk)
                            else:
                                self.canvas.itemconfig(self.qr_image_item, image=self.qr_img_tk)
                                self.canvas.tag_raise(self.qr_image_item)
                        self.canvas.itemconfig(self.txt_status, text="SCAN QR SEBELUM PERGI", fill="yellow")
                    else:
                        self.no_person_frames += 1
                        if self.no_person_frames > 30: 
                            self.qr_session_active = False 
                            if self.qr_image_item:
                                self.canvas.delete(self.qr_image_item)
                                self.qr_image_item = None

                if not self.qr_session_active:
                    # STANDBY HITAM
                    self.canvas.itemconfig(self.image_item, image='') 
                    self.canvas.itemconfig(self.txt_status, text="")
                    # REVISI: Pastikan teks standby muncul dengan ukuran pas
                    self.canvas.itemconfig(self.txt_main_display, 
                                           text="READY\nSILAKAN AMBIL REMOTE", 
                                           font=("Arial", 60, "bold"), fill="white")
                    self.canvas.tag_raise(self.txt_main_display)

        self.window.after(10, self.update_loop)

    def serial_monitor(self):
        while True:
            if self.arduino and self.arduino.in_waiting > 0:
                try:
                    line = self.arduino.readline().decode('utf-8', errors='ignore').strip()
                    if line == "SYS:ON":
                        self.window.after(0, self.start_new_session)
                    elif line == "SYS:OFF":
                        self.window.after(0, self.end_session_logic)
                    elif line.startswith("TRIG:SHOOT"):
                        code = line.split("|")[1]
                        if self.sys_active: self.window.after(0, lambda c=code: self.handle_trigger(c))
                except: pass
            time.sleep(0.05)

if __name__ == "__main__":
    root = tk.Tk()
    app = SmartPhotobooth(root)
    root.mainloop()