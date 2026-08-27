from pathlib import Path
from PySide6.QtCore import Qt, QTimer, QPoint, Signal
from PySide6.QtGui import QPixmap, QFont
from PySide6.QtWidgets import (QWidget, QLabel, QVBoxLayout, QHBoxLayout,
                               QMenu, QLineEdit, QPushButton, QListWidget,
                               QListWidgetItem)

from .animation import AnimationPlayer
from .behavior import PetBehavior
from core.stock_data import StockData


class PetWindow(QWidget):
    """桌宠窗口 - 大猫猫"""

    stock_added = Signal(str, str)
    stock_removed = Signal(str)

    def __init__(self, asset_path="assets/pets/cat", scale=1.0):
        super().__init__()

        self.asset_path = Path(asset_path)
        self.scale = scale
        self.stock_quotes = {}
        self.drag_position = None
        self.current_stock_code = None
        self.stock_data = StockData()

        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.resize(int(240 * scale), int(200 * scale))

        # 主布局
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(5, 5, 5, 5)
        self.main_layout.setSpacing(0)  # 猫猫和文字贴紧

        # 桌宠图像（大猫猫）
        self.image_label = QLabel()
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setText("🐱")
        self.image_label.setStyleSheet("font-size: 100px; background: transparent;")
        self.image_label.setFixedHeight(130)  # 缩小高度让猫猫贴紧文字
        self.main_layout.addWidget(self.image_label)

        # 股票信息标签
        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignCenter)
        self.info_label.setFixedHeight(30)
        bold_font = QFont()
        bold_font.setPointSize(13)
        bold_font.setBold(True)
        self.info_label.setFont(bold_font)
        self.info_label.setStyleSheet("""
            QLabel {
                color: white;
                background: rgba(0, 0, 0, 150);
                border-radius: 5px;
                padding: 3px;
            }
        """)
        self.main_layout.addWidget(self.info_label)

        # 紧凑的股票管理面板（默认隐藏）
        self.management_panel = QWidget(self)
        self.management_panel.setStyleSheet("""
            QWidget {
                background: rgba(30, 30, 30, 230);
                border-radius: 8px;
            }
            QLineEdit {
                background: white;
                border: 1px solid #555;
                border-radius: 4px;
                padding: 5px 8px;
                font-size: 13px;
                font-weight: bold;
                color: #333;
            }
            QPushButton {
                background: #2196f3;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #1976d2;
            }
            QListWidget {
                background: rgba(50, 50, 50, 230);
                border: 1px solid #555;
                border-radius: 4px;
                font-size: 13px;
                font-weight: bold;
                color: white;
            }
            QListWidget::item {
                padding: 5px;
            }
            QListWidget::item:selected {
                background: #2196f3;
                color: white;
            }
        """)

        panel_layout = QVBoxLayout(self.management_panel)
        panel_layout.setContentsMargins(6, 6, 6, 6)
        panel_layout.setSpacing(4)

        # 搜索框
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("搜索股票代码/名称/拼音...")
        self.search_input.setFixedHeight(28)
        search_font = QFont()
        search_font.setPointSize(12)
        search_font.setBold(True)
        self.search_input.setFont(search_font)
        panel_layout.addWidget(self.search_input)

        # 联想弹出框
        self.popup = QListWidget()
        self.popup.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.popup.setFocusPolicy(Qt.NoFocus)
        popup_font = QFont()
        popup_font.setPointSize(12)
        popup_font.setBold(True)
        self.popup.setFont(popup_font)
        self.popup.setStyleSheet("""
            QListWidget {
                border: 2px solid #2196f3;
                background: white;
                font-size: 13px;
                font-weight: bold;
            }
            QListWidget::item {
                padding: 6px;
            }
            QListWidget::item:hover {
                background: #e3f2fd;
            }
            QListWidget::item:selected {
                background: #2196f3;
                color: white;
            }
        """)

        self.search_input.textChanged.connect(self.on_search_text_changed)
        self.popup.itemClicked.connect(self.on_popup_item_selected)

        # 按钮行
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(4)

        self.add_btn = QPushButton("➕ 添加")
        self.add_btn.setFixedHeight(26)
        self.add_btn.clicked.connect(self.add_stock_from_search)

        self.remove_btn = QPushButton("❌ 删除")
        self.remove_btn.setFixedHeight(26)
        self.remove_btn.setStyleSheet("""
            QPushButton {
                background: #f44336;
                color: white;
                border: none;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background: #d32f2f;
            }
        """)
        self.remove_btn.clicked.connect(self.remove_selected_stock)

        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.remove_btn)
        panel_layout.addLayout(btn_layout)

        # 股票列表
        self.stock_list = QListWidget()
        self.stock_list.setFixedHeight(80)
        list_font = QFont()
        list_font.setPointSize(12)
        list_font.setBold(True)
        self.stock_list.setFont(list_font)
        panel_layout.addWidget(self.stock_list)

        self.management_panel.setFixedWidth(230)
        self.management_panel.setFixedHeight(160)
        self.management_panel.hide()

        self.main_layout.addWidget(self.management_panel)

        # 动画
        self.animation = AnimationPlayer(fps=8)
        self.animation.frame_changed.connect(self.set_frame)

        # 行为
        self.behavior = PetBehavior(self)

    def set_frame(self, pixmap):
        scaled = pixmap.scaled(
            int(120 * self.scale),
            int(120 * self.scale),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)

    def on_search_text_changed(self, text):
        if len(text) < 1:
            self.popup.hide()
            return

        results = self.stock_data.search(text, limit=5)

        if results:
            self.popup.clear()
            for result in results:
                item_text = f"{result['name']} ({result['code']})"
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, result)
                self.popup.addItem(item)

            self.popup.setFixedWidth(230)
            self.popup.setFixedHeight(min(len(results) * 28, 140))

            pos = self.search_input.mapToGlobal(self.search_input.rect().bottomLeft())
            self.popup.move(pos)
            self.popup.show()
        else:
            self.popup.hide()

    def on_popup_item_selected(self, item):
        result = item.data(Qt.UserRole)
        if result:
            self.search_input.setText(result['name'])
            self.search_input.setProperty('stock_code', result['code'])
            self.search_input.setProperty('stock_name', result['name'])
            self.popup.hide()

    def add_stock_from_search(self):
        code = self.search_input.property('stock_code')
        name = self.search_input.property('stock_name')

        if not code:
            query = self.search_input.text().strip()
            if query:
                results = self.stock_data.search(query, limit=1)
                if results:
                    code = results[0]['code']
                    name = results[0]['name']

        if code:
            for i in range(self.stock_list.count()):
                if code in self.stock_list.item(i).text():
                    return

            self.stock_list.addItem(f"{name} ({code})")
            self.stock_added.emit(code, name)
            self.search_input.clear()
            self.search_input.setProperty('stock_code', None)
            self.search_input.setProperty('stock_name', None)

    def remove_selected_stock(self):
        current = self.stock_list.currentItem()
        if current:
            code = current.text().split("(")[-1].strip(")")
            self.stock_list.takeItem(self.stock_list.row(current))
            self.stock_removed.emit(code)

    def toggle_management_panel(self):
        if self.management_panel.isVisible():
            self.management_panel.hide()
            self.resize(int(240 * self.scale), int(200 * self.scale))
        else:
            self.management_panel.show()
            self.resize(int(240 * self.scale), int(370 * self.scale))
            self.search_input.setFocus()

    def update_quotes(self, quotes):
        self.stock_quotes = {q['code']: q for q in quotes if 'error' not in q}
        if not self.stock_quotes:
            return

        if self.current_stock_code and self.current_stock_code in self.stock_quotes:
            self.show_stock_info(self.current_stock_code)
        else:
            first_code = list(self.stock_quotes.keys())[0]
            self.current_stock_code = first_code
            self.show_stock_info(first_code)

    def show_stock_info(self, code):
        quote = self.stock_quotes.get(code)
        if not quote:
            return

        self.current_stock_code = code

        change = quote['change_percent']
        color = "#ff3333" if change >= 0 else "#33ff33"
        sign = "+" if change >= 0 else ""

        self.info_label.setText(
            f"<span style='color:{color}; font-size:13px; font-weight:bold;'>"
            f"{quote['name']} ¥{quote['price']:.2f} {sign}{change:.2f}%"
            f"</span>"
        )

        if change > 0:
            self.image_label.setText("😺")
        elif change < 0:
            self.image_label.setText("😿")
        else:
            self.image_label.setText("🐱")

    def switch_stock(self, code):
        self.current_stock_code = code
        self.show_stock_info(code)

    def show_alert(self, message):
        self.info_label.setText(
            f"<span style='color:yellow; font-size:13px; font-weight:bold;'>⚠️ {message}</span>"
        )
        self.image_label.setText("🚨")
        QTimer.singleShot(5000, self.restore_from_alert)

    def restore_from_alert(self):
        if self.current_stock_code and self.current_stock_code in self.stock_quotes:
            self.show_stock_info(self.current_stock_code)

    def contextMenuEvent(self, event):
        menu = QMenu(self)

        menu.addAction("📊 股票管理", self.toggle_management_panel)

        menu.addSeparator()

        if self.stock_quotes:
            stock_menu = menu.addMenu("切换股票")
            for code, quote in self.stock_quotes.items():
                prefix = "✅ " if code == self.current_stock_code else ""
                action = stock_menu.addAction(f"{prefix}{quote['name']} ({code})")
                action.triggered.connect(lambda checked, c=code: self.switch_stock(c))

        menu.addSeparator()

        behavior_menu = menu.addMenu("桌宠行为")
        behavior_menu.addAction("随机游走", self.behavior.random_walk)
        behavior_menu.addAction("跳跃", self.behavior.jump)
        behavior_menu.addAction("跳舞", self.behavior.dance)

        menu.addSeparator()
        menu.addAction("隐藏桌宠", self.hide)
        menu.addAction("退出", self.force_quit)

        menu.exec_(event.globalPos())

    def force_quit(self):
        """强制退出"""
        import os
        os._exit(0)

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = (
                    event.globalPosition().toPoint() -
                    self.frameGeometry().topLeft()
            )

    def mouseMoveEvent(self, event):
        if self.drag_position and event.buttons() & Qt.LeftButton:
            self.move(
                event.globalPosition().toPoint() -
                self.drag_position
            )

    def mouseReleaseEvent(self, event):
        self.drag_position = None

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.toggle_management_panel()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.popup.hide()
            if self.management_panel.isVisible():
                self.toggle_management_panel()
        elif event.key() == Qt.Key_Return:
            if self.popup.isVisible():
                item = self.popup.currentItem()
                if item:
                    self.on_popup_item_selected(item)
        elif event.key() == Qt.Key_Down and self.popup.isVisible():
            current = self.popup.currentRow()
            if current < self.popup.count() - 1:
                self.popup.setCurrentRow(current + 1)
        elif event.key() == Qt.Key_Up and self.popup.isVisible():
            current = self.popup.currentRow()
            if current > 0:
                self.popup.setCurrentRow(current - 1)

        super().keyPressEvent(event)