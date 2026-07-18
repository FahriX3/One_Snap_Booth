import tkinter as tk
from PIL import Image, ImageTk
import cv2
import time
import threading

class CameraTester:
    def __init__(self, window):
        self.window = window
        self.window.title("Kamera Test UI Only")
        self.window.attributes("-fullscreen", True)
        self.window.configure(bg="black")
        self.window.bind("<Escape>", lambda e: self.window.attributes("-fullscreen", False))
        
        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()

        self.canvas = tk.Canvas(window, width=self.screen_width, height=self.screen_height, bg="black", highlightthickness=0)
        self.canvas.pack()

        self.image_item = self.canvas.create_image(0, 0, anchor="nw")
        
        self.fps_text = self.canvas.create_text(50, 50, text="FPS: 0", fill="lime", font=("Arial", 30, "bold"), anchor="nw")

        self.cap = None
        self.camera_running = False
        self.display_frame = None
        self.ret = False
        
        # Optimasi super penting: Jangan gambar ulang frame yang sama!
        self.new_frame_available = False
        
        # Untuk hitung FPS beneran di layar
        self.frame_count = 0
        self.last_fps_time = time.time()

        threading.Thread(target=self.init_camera, daemon=True).start()

    def init_camera(self):
        print("Membuka Kamera MSMF...")
        self.cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
        if not self.cap.isOpened():
            print("Gagal buka kamera!")
            return
            
        self.cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
        self.cap.set(cv2.CAP_PROP_FPS, 30)
        
        self.camera_running = True
        threading.Thread(target=self.camera_read_thread, daemon=True).start()
        
        self.update_loop()

    def camera_read_thread(self):
        while self.camera_running:
            ret, frame = self.cap.read()
            if ret:
                frame = cv2.flip(frame, 1)
                
                # Resize cuma dilakukan kalau ukuran layar beda sama 1080p
                if frame.shape[1] != self.screen_width or frame.shape[0] != self.screen_height:
                    frame = cv2.resize(frame, (self.screen_width, self.screen_height))
                    
                self.display_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.ret = True
                self.new_frame_available = True
            else:
                time.sleep(0.01)

    def update_loop(self):
        # 1. HANYA render kalau ada gambar baru dari kamera! 
        # Kalau ga diginiin, Tkinter bakal maksa CPU ngerender foto yang sama 1000x sedetik (Bikin ngelag parah)
        if self.ret and self.display_frame is not None and self.new_frame_available:
            self.new_frame_available = False # Reset flag
            
            frame_rgb = self.display_frame
            self.img_tk = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
            self.canvas.itemconfig(self.image_item, image=self.img_tk)
            
            # Hitung FPS Real
            self.frame_count += 1
            if time.time() - self.last_fps_time >= 1.0:
                fps = self.frame_count
                self.canvas.itemconfig(self.fps_text, text=f"FPS: {fps}")
                self.frame_count = 0
                self.last_fps_time = time.time()

        self.window.after(1, self.update_loop)

if __name__ == "__main__":
    root = tk.Tk()
    app = CameraTester(root)
    root.mainloop()
