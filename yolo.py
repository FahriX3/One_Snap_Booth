from ultralytics import YOLO
import cv2

# Pakai model Nano supaya CPU nggak nangis
model = YOLO('yolov8n.pt') 

# Gunakan CAP_DSHOW untuk Windows
cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Set resolusi biar nggak keberatan (opsional)
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

print("Photobooth Ready! Tekan 'q' buat stop.")

while True:
    success, frame = cap.read()
    
    if not success:
        print("Gagal ambil gambar dari kamera. Cek kabel atau tutup aplikasi kamera lain.")
        break

    # Jalankan deteksi (stream=True lebih hemat memori)
    # classes=0 artinya cuma deteksi orang (manusia)
    results = model(frame, classes=0, conf=0.5, device='cpu', verbose=False)

    # Gambar kotak deteksi
    annotated_frame = results[0].plot()
    
    cv2.imshow("Photobooth AI", annotated_frame)
    
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()