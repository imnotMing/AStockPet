from PySide6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PySide6.QtCore import Signal


class SettingsWindow(QDialog):
    """设置窗口"""

    settings_changed = Signal()

    def __init__(self, database, parent=None):
        super().__init__(parent)
        self.db = database
        self.setWindowTitle("AStockPet 设置")
        self.resize(400, 300)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("设置"))
        layout.addWidget(QLabel("功能开发中..."))

        btn_layout = QHBoxLayout()
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(self.accept)
        btn_layout.addStretch()
        btn_layout.addWidget(close_btn)
        layout.addLayout(btn_layout)