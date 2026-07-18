import cv2
import time

def main():
    print("Membuka Kamera MSMF murni (tanpa Tkinter)...")
    
    # Inisialisasi Kamera
    cap = cv2.VideoCapture(0, cv2.CAP_MSMF)
    
    # Paksa Hardware Acceleration (Bila didukung)
    cap.set(cv2.CAP_PROP_HW_ACCELERATION, cv2.VIDEO_ACCELERATION_ANY)
    
    # Atur Codec dan Resolusi
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    # cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    # Gunakan 1080 karena umumnya webcam Full HD
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    cap.set(cv2.CAP_PROP_FPS, 30)

    if not cap.isOpened():
        print("Gagal membuka kamera!")
        return

    # Buat Window OpenCV Fullscreen
    cv2.namedWindow("Kamera Windows Asli", cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty("Kamera Windows Asli", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    print("Kamera Terbuka! Tekan tombol 'ESC' untuk keluar.")

    frame_count = 0
    start_time = time.time()
    last_print = time.time()

    while True:
        # Trik untuk membuang buffer lama (jika kamera lagging di backend)
        # cap.grab() bisa mempercepat kalau ada antrean frame
        ret, frame = cap.read()
        
        if not ret:
            print("Gagal membaca frame...")
            continue
            
        # Balik gambar seperti cermin
        frame = cv2.flip(frame, 1)

        # Hitung FPS
        frame_count += 1
        now = time.time()
        if now - last_print >= 1.0:
            fps = frame_count / (now - last_print)
            print(f"FPS Asli dari hardware: {fps:.1f}")
            frame_count = 0
            last_print = now

        # Render langsung pakai C++ (OpenCV), jauh lebih ngebut dari Tkinter
        cv2.imshow("Kamera Windows Asli", frame)

        # Tombol ESC untuk keluar (Tunggu 1ms)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    # Bersihkan
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
