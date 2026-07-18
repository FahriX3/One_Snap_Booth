import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from PyQt6.QtMultimedia import QCamera, QMediaCaptureSession, QMediaDevices
from PyQt6.QtMultimediaWidgets import QVideoWidget
from PyQt6.QtCore import Qt

class NativeCameraApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Tes Kamera Native Windows (PyQt6)")
        
        # Fullscreen
        self.showFullScreen()
        
        # Layout
        central_widget = QWidget(self)
        central_widget.setStyleSheet("background-color: black;")
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Widget Video (Langsung ngobrol ke VGA pakai DirectX)
        self.video_widget = QVideoWidget()
        layout.addWidget(self.video_widget)
        
        # Cari Kamera
        cameras = QMediaDevices.videoInputs()
        if not cameras:
            print("Kamera tidak ditemukan!")
            sys.exit(1)
            
        self.camera = QCamera(cameras[0]) # Pakai kamera pertama
        
        # Sambungkan Kamera langsung ke Layar (Zero-Copy)
        self.capture_session = QMediaCaptureSession()
        self.capture_session.setCamera(self.camera)
        self.capture_session.setVideoOutput(self.video_widget)
        
        # Jalankan
        self.camera.start()

    # Tombol ESC buat keluar
    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            self.close()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = NativeCameraApp()
    window.show()
    sys.exit(app.exec())
