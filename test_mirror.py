import sys
from PyQt6.QtWidgets import QApplication, QGraphicsView, QGraphicsScene
from PyQt6.QtMultimedia import QCamera, QMediaCaptureSession, QMediaDevices
from PyQt6.QtMultimediaWidgets import QGraphicsVideoItem
from PyQt6.QtCore import QSizeF, Qt
from PyQt6.QtGui import QTransform
import time

app = QApplication(sys.argv)
view = QGraphicsView()
view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
scene = QGraphicsScene()
view.setScene(scene)

video_item = QGraphicsVideoItem()
video_item.setSize(QSizeF(640, 480))
scene.addItem(video_item)

camera = QCamera(QMediaDevices.defaultVideoInput())
capture_session = QMediaCaptureSession()
capture_session.setCamera(camera)
capture_session.setVideoOutput(video_item)

# Flip the view to see if it mirrors the video item!
view.setTransform(QTransform().scale(-1, 1))

camera.start()
view.show()

# Quit after 3 seconds so we don't hang
from PyQt6.QtCore import QTimer
QTimer.singleShot(3000, app.quit)

sys.exit(app.exec())
