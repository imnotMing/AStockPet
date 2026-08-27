import random
import math
from PySide6.QtCore import QObject, QTimer, QPoint, QPropertyAnimation, QEasingCurve
from PySide6.QtWidgets import QApplication


class PetBehavior(QObject):
    """桌宠行为系统"""

    def __init__(self, pet_window):
        super().__init__()
        self.pet = pet_window
        self.walk_timer = QTimer()
        self.walk_timer.timeout.connect(self.random_walk)
        self.animation = None
        self.is_walking = False
        self.schedule_next_walk()

    def schedule_next_walk(self):
        interval = random.randint(3000, 8000)
        self.walk_timer.start(interval)

    def random_walk(self):
        if self.is_walking:
            return

        self.walk_timer.stop()
        self.is_walking = True

        screen = QApplication.primaryScreen().geometry()
        current = self.pet.pos()

        max_x = screen.width() - self.pet.width()
        max_y = screen.height() - self.pet.height()

        target_x = random.randint(0, max(0, max_x))
        target_y = random.randint(0, max(0, max_y))

        self.animation = QPropertyAnimation(self.pet, b"pos")
        self.animation.setDuration(random.randint(3000, 8000))
        self.animation.setStartValue(current)
        self.animation.setEndValue(QPoint(target_x, target_y))
        self.animation.setEasingCurve(QEasingCurve.InOutQuad)
        self.animation.finished.connect(self.on_walk_finished)
        self.animation.start()

    def on_walk_finished(self):
        self.is_walking = False
        self.schedule_next_walk()

    def jump(self):
        if self.is_walking:
            return
        current = self.pet.pos()
        self.animation = QPropertyAnimation(self.pet, b"pos")
        self.animation.setDuration(1000)
        self.animation.setKeyValueAt(0, current)
        self.animation.setKeyValueAt(0.3, current + QPoint(50, -100))
        self.animation.setKeyValueAt(0.5, current + QPoint(100, -150))
        self.animation.setKeyValueAt(0.7, current + QPoint(150, -100))
        self.animation.setKeyValueAt(1, current + QPoint(200, 0))
        self.animation.setEasingCurve(QEasingCurve.OutQuad)
        self.animation.start()

    def dance(self):
        if self.is_walking:
            return
        current = self.pet.pos()
        self.animation = QPropertyAnimation(self.pet, b"pos")
        self.animation.setDuration(3000)
        for i in range(30):
            key = i / 30
            x_offset = int(60 * math.sin(key * math.pi * 6))
            y_offset = int(40 * math.sin(key * math.pi * 12))
            self.animation.setKeyValueAt(key, current + QPoint(x_offset, y_offset))
        self.animation.setEasingCurve(QEasingCurve.Linear)
        self.animation.start()

    def stop(self):
        self.walk_timer.stop()
        if self.animation:
            self.animation.stop()