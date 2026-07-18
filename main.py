import tkinter as tk
import cv2
from PIL import Image, ImageTk
os_import = __import__('os') # Import OS untuk folder
import uuid
import winsound

class FullScreenPhotoBooth:
    def __init__(self, window):
        self.window = window
        self.window.title("Photobooth Pro")
        
        # --- MODE FULL SCREEN ---
        self.window.attributes("-fullscreen", True)
        self.window.configure(bg="black")
        
        # Bind tombol ESC buat keluar dari Full Screen
        self.window.bind("<Escape>", lambda e: self.window.attributes("-fullscreen", False))
        
        # Ambil ukuran layar monitor otomatis
        self.screen_width = self.window.winfo_screenwidth()
        self.screen_height = self.window.winfo_screenheight()
        
        # --- KONFIGURASI FOLDER ---
        self.output_folder = "hasil_foto"
        if not os_import.path.exists(self.output_folder):
            os_import.makedirs(self.output_folder)
            
        self.current_session_id = None
        self.is_flashing = False
        
        # --- KAMERA ---
        self.cap = cv2.VideoCapture(0)
        # Set resolusi internal kamera ke 720p atau lebih biar gak pecah saat di-stretch
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        # --- UI ELEMENTS ---
        # Canvas Full Screen
        self.canvas = tk.Canvas(window, width=self.screen_width, height=self.screen_height, 
                                bg="black", highlightthickness=0)
        self.canvas.pack()

        # Overlay Tulisan ID & Instruksi (Biar estetik di pojok atas)
        self.txt_id = self.canvas.create_text(50, 50, text="TEKAN SPACE UNTUK MULAI", 
                                             fill="white", font=("Arial", 24, "bold"), anchor="nw")

        # --- BINDING TOMBOL FISIK ---
        # Spasi buat Sesi Baru, Enter buat Foto
        self.window.bind("<space>", lambda e: self.start_new_session())
        self.window.bind("<Return>", lambda e: self.take_photo())

        self.update_webcam()
        self.window.mainloop()

    def start_new_session(self):
        self.current_session_id = str(uuid.uuid4())[:8].upper()
        self.photo_counter = 0
        self.session_path = os_import.path.join(self.output_folder, self.current_session_id)
        
        if not os_import.path.exists(self.session_path):
            os_import.makedirs(self.session_path)
            
        self.canvas.itemconfig(self.txt_id, text=f"ID USER: {self.current_session_id} | TEKAN ENTER")
        print(f"Sesi Baru: {self.current_session_id}")

    def take_photo(self):
        if not self.current_session_id:
            self.start_new_session()
            
        self.is_flashing = True
        winsound.Beep(800, 100)
        
        ret, frame = self.cap.read()
        if ret:
            self.photo_counter += 1
            file_name = f"foto_{self.photo_counter}.jpg"
            save_path = os_import.path.join(self.session_path, file_name)
            cv2.imwrite(save_path, frame)
            print(f"Saved: {save_path}")

    def update_webcam(self):
        ret, frame = self.cap.read()
        if ret:
            # Flip kamera biar kayak cermin (opsional, tapi user lebih suka)
            frame = cv2.flip(frame, 1)
            
            # Resize frame kamera ke ukuran full monitor
            frame = cv2.resize(frame, (self.screen_width, self.screen_height))
            
            # Konversi warna
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Efek Flash
            if self.is_flashing:
                # Timpa dengan warna putih full
                frame_rgb[:, :] = [255, 255, 255]
                self.is_flashing = False

            # Tampilkan
            self.img_tk = ImageTk.PhotoImage(image=Image.fromarray(frame_rgb))
            self.canvas.create_image(0, 0, image=self.img_tk, anchor="nw")
            
            # Pindahkan teks ID ke paling depan biar gak ketutup gambar
            self.canvas.tag_raise(self.txt_id)
        
        self.window.after(10, self.update_webcam)

if __name__ == "__main__":
    root = tk.Tk()
    app = FullScreenPhotoBooth(root)