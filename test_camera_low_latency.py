import cv2
import time

def main():
    print("Mencoba Backend DSHOW (DirectShow) Low-Latency...")
    
    # Gunakan DSHOW (DirectShow) yang terkadang punya latensi lebih rendah di Windows lama
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    # URUTAN SANGAT KRUSIAL: Harus set MJPG dulu sebelum resolusi!
    # Kalau kebalik, kamera bakal maksa pakai YUY2 yang bikin 5 FPS doang.
    cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc('M', 'J', 'P', 'G'))
    
    # Set Resolusi dan FPS
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1920)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 1080)
    cap.set(cv2.CAP_PROP_FPS, 30)
    
    # RAHASIA MENGHILANGKAN DELAY:
    # Set buffer size ke 1 frame saja. (Bawaannya OpenCV suka nyimpan 3-5 frame yang bikin delay/stutter)
    cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)

    if not cap.isOpened():
        print("Gagal membuka kamera!")
        return

    cv2.namedWindow("Test Low Latency", cv2.WND_PROP_FULLSCREEN)
    cv2.setWindowProperty("Test Low Latency", cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    print("Kamera Terbuka! Perhatikan apakah delay/stutter sudah hilang.")

    frame_count = 0
    start_time = time.time()
    last_print = time.time()

    while True:
        ret, frame = cap.read()
        
        if not ret:
            continue
            
        frame = cv2.flip(frame, 1)

        # Hitung FPS
        frame_count += 1
        now = time.time()
        if now - last_print >= 1.0:
            fps = frame_count / (now - last_print)
            print(f"FPS: {fps:.1f}")
            frame_count = 0
            last_print = now

        cv2.imshow("Test Low Latency", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
