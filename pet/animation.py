from pathlib import Path
from PySide6.QtCore import QObject, Signal, QTimer
from PySide6.QtGui import QPixmap


class AnimationPlayer(QObject):
    """动画播放器"""

    frame_changed = Signal(QPixmap)

    def __init__(self, fps=8):
        super().__init__()
        self.frames = []
        self.index = 0
        self.timer = QTimer()
        self.timer.timeout.connect(self.next_frame)
        self.timer.setInterval(int(1000 / fps))

    def load(self, folder):
        self.frames.clear()
        folder = Path(folder)
        if folder.exists():
            files = sorted(folder.glob("*.png"))
            for file in files:
                pixmap = QPixmap(str(file))
                if not pixmap.isNull():
                    self.frames.append(pixmap)
        self.index = 0

    def start(self):
        if self.frames:
            self.timer.start()
            self.frame_changed.emit(self.frames[0])

    def stop(self):
        self.timer.stop()

    def next_frame(self):
        if not self.frames:
            return
        self.index += 1
        if self.index >= len(self.frames):
            self.index = 0
        self.frame_changed.emit(self.frames[self.index])