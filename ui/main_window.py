from PySide6.QtCore import Signal, Qt
from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                               QListWidget, QLineEdit, QPushButton, QLabel,
                               QMessageBox, QGroupBox, QListWidgetItem)

from core.stock_data import StockData


class SearchLineEdit(QLineEdit):
    """带联想的搜索框"""

    def __init__(self, stock_data):
        super().__init__()
        self.stock_data = stock_data

        self.popup = QListWidget()
        self.popup.setWindowFlags(Qt.Popup | Qt.FramelessWindowHint)
        self.popup.setFocusPolicy(Qt.NoFocus)
        self.popup.setStyleSheet("""
            QListWidget {
                border: 2px solid #2196f3;
                background: white;
                font-size: 14px;
                border-radius: 5px;
            }
            QListWidget::item {
                padding: 8px;
                border-bottom: 1px solid #f0f0f0;
            }
            QListWidget::item:hover { background: #e3f2fd; }
            QListWidget::item:selected { background: #2196f3; color: white; }
        """)

        self.textChanged.connect(self.on_text_changed)
        self.popup.itemClicked.connect(self.on_item_selected)

    def on_text_changed(self, text):
        if len(text) < 1:
            self.popup.hide()
            return

        results = self.stock_data.search(text, limit=10)

        if results:
            self.popup.clear()
            for result in results:
                item_text = f"{result['name']} ({result['code']}) - {result['board']}"
                item = QListWidgetItem(item_text)
                item.setData(Qt.UserRole, result)
                self.popup.addItem(item)

            self.popup.setFixedWidth(max(self.width(), 350))
            self.popup.setFixedHeight(min(len(results) * 40, 400))

            pos = self.mapToGlobal(self.rect().bottomLeft())
            self.popup.move(pos)
            self.popup.show()
        else:
            self.popup.hide()

    def on_item_selected(self, item):
        result = item.data(Qt.UserRole)
        if result:
            self.setText(result['name'])
            self.setProperty('stock_code', result['code'])
            self.setProperty('stock_name', result['name'])
            self.popup.hide()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Down and self.popup.isVisible():
            current = self.popup.currentRow()
            if current < self.popup.count() - 1:
                self.popup.setCurrentRow(current + 1)
            return
        elif event.key() == Qt.Key_Up and self.popup.isVisible():
            current = self.popup.currentRow()
            if current > 0:
                self.popup.setCurrentRow(current - 1)
            return
        elif event.key() == Qt.Key_Return:
            if self.popup.isVisible():
                item = self.popup.currentItem()
                if item:
                    self.on_item_selected(item)
                    return
        elif event.key() == Qt.Key_Escape:
            self.popup.hide()
            return

        super().keyPressEvent(event)

    def get_selected_stock(self):
        code = self.property('stock_code')
        name = self.property('stock_name')
        if code:
            return {'code': code, 'name': name or ''}
        return None


class MainWindow(QMainWindow):
    """主窗口"""

    stock_added = Signal(str, str)
    stock_removed = Signal(str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("AStockPet - 股票管理")
        self.resize(500, 600)

        self.stock_data = StockData()
        self.setup_ui()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)

        title = QLabel("📈 A股盯盘助手")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin: 10px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        search_group = QGroupBox("添加股票（代码/名称/拼音）")
        search_layout = QVBoxLayout()

        self.search_input = SearchLineEdit(self.stock_data)
        self.search_input.setPlaceholderText("输入代码、名称或拼音，如：600519、茅台、maotai")
        self.search_input.setMinimumHeight(40)
        self.search_input.setStyleSheet("""
            QLineEdit {
                padding: 10px;
                font-size: 14px;
                border: 2px solid #ddd;
                border-radius: 5px;
            }
            QLineEdit:focus { border-color: #2196f3; }
        """)
        search_layout.addWidget(self.search_input)

        btn_layout = QHBoxLayout()

        self.add_button = QPushButton("➕ 添加")
        self.add_button.setStyleSheet("""
            QPushButton {
                padding: 8px 20px;
                background: #2196f3;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover { background: #1976d2; }
        """)

        self.remove_button = QPushButton("❌ 删除")
        self.remove_button.setStyleSheet("""
            QPushButton {
                padding: 8px 20px;
                background: #f44336;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover { background: #d32f2f; }
        """)

        btn_layout.addWidget(self.add_button)
        btn_layout.addWidget(self.remove_button)
        search_layout.addLayout(btn_layout)

        search_group.setLayout(search_layout)
        layout.addWidget(search_group)

        layout.addWidget(QLabel("自选股列表:"))

        self.stock_list = QListWidget()
        self.stock_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ddd;
                border-radius: 5px;
                font-size: 14px;
            }
            QListWidget::item { padding: 10px; }
            QListWidget::item:selected {
                background: #e3f2fd;
                color: #1976d2;
            }
        """)
        layout.addWidget(self.stock_list)

        self.status_label = QLabel(f"就绪（缓存：{len(self.stock_data.stocks)} 只股票，支持联网搜索）")
        self.status_label.setStyleSheet("color: gray; padding: 5px;")
        layout.addWidget(self.status_label)

        self.add_button.clicked.connect(self.add_stock)
        self.remove_button.clicked.connect(self.remove_stock)
        self.search_input.returnPressed.connect(self.add_stock)

    def add_stock(self):
        stock_info = self.search_input.get_selected_stock()

        if not stock_info:
            query = self.search_input.text().strip()
            if not query:
                QMessageBox.warning(self, "提示", "请输入股票代码、名称或拼音")
                return

            results = self.stock_data.search(query, limit=1)
            if results:
                stock_info = results[0]
            else:
                QMessageBox.warning(self, "未找到", f"未找到股票：{query}")
                return

        code = stock_info['code']
        name = stock_info['name']

        for i in range(self.stock_list.count()):
            if code in self.stock_list.item(i).text():
                QMessageBox.information(self, "提示", f"{name} ({code}) 已在列表中")
                return

        self.stock_list.addItem(f"{name} ({code})")
        self.stock_added.emit(code, name)

        self.search_input.clear()
        self.search_input.setProperty('stock_code', None)
        self.search_input.setProperty('stock_name', None)

        self.status_label.setText(f"✅ 已添加 {name} ({code})")

    def remove_stock(self):
        current = self.stock_list.currentItem()
        if not current:
            QMessageBox.information(self, "提示", "请选择要删除的股票")
            return

        code = current.text().split("(")[-1].strip(")")
        self.stock_list.takeItem(self.stock_list.row(current))
        self.stock_removed.emit(code)

    def set_stocks(self, stocks):
        self.stock_list.clear()
        for stock in stocks:
            if isinstance(stock, dict):
                self.stock_list.addItem(f"{stock['name']} ({stock['code']})")
            else:
                self.stock_list.addItem(stock)

    def set_status(self, text):
        self.status_label.setText(text)