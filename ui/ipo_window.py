from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QPushButton,
                               QGroupBox, QFrame, QScrollArea, QHBoxLayout)
from core.ipo_calendar import IPOCalendar


class IPOWindow(QWidget):
    """打新窗口 - 带板块区分"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("📈 每日打新")
        self.resize(550, 650)

        self.ipo_calendar = IPOCalendar()

        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("📈 每日打新")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22px; font-weight: bold; margin: 10px;")
        layout.addWidget(title)

        self.refresh_button = QPushButton("🔄 刷新数据（联网）")
        self.refresh_button.setStyleSheet("""
            QPushButton {
                padding: 10px;
                background: #2196f3;
                color: white;
                border: none;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover { background: #1976d2; }
            QPushButton:disabled { background:#90caf9; }
        """)
        self.refresh_button.clicked.connect(self.refresh_data)
        layout.addWidget(self.refresh_button)

        self.status_label = QLabel("正在加载...")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: gray; padding: 5px;")
        layout.addWidget(self.status_label)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        self.scroll_layout = QVBoxLayout(scroll_content)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

    def _code_to_board(self, code: str) -> str:
        """根据股票代码判断板块，替代接口缺失的board字段"""
        code = str(code).strip()
        if code.startswith("688"):
            return "科创板"
        elif code.startswith("30"):
            return "创业板"
        elif code.startswith("8") or code.startswith("43"):
            return "北交所"
        elif code.startswith("60"):
            return "沪市主板"
        elif code.startswith("00"):
            return "深市主板"
        return "其他"

    def refresh_data(self):
        """刷新数据，增加异常捕获"""
        self.refresh_button.setEnabled(False)
        self.status_label.setText("正在联网获取数据...")

        # 清空布局
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        try:
            # 今日可申购
            today_ipos = self.ipo_calendar.get_today_ipo()

            today_group = QGroupBox(f"📅 今日可申购 ({len(today_ipos)}只)")
            today_group.setStyleSheet(self._group_style("#ff9800"))
            today_layout = QVBoxLayout(today_group)

            if today_ipos:
                for ipo in today_ipos:
                    card = self.create_ipo_card(ipo)
                    today_layout.addWidget(card)
            else:
                no_data = QLabel("今日无新股申购\n（如有新股，点击刷新按钮获取）")
                no_data.setAlignment(Qt.AlignCenter)
                no_data.setStyleSheet("color: gray; padding: 20px;")
                today_layout.addWidget(no_data)

            self.scroll_layout.addWidget(today_group)

            # 即将申购
            upcoming_ipos = self.ipo_calendar.get_upcoming_ipo(days=7)

            upcoming_group = QGroupBox(f"📆 即将申购（7天内，{len(upcoming_ipos)}只）")
            upcoming_group.setStyleSheet(self._group_style("#2196f3"))
            upcoming_layout = QVBoxLayout(upcoming_group)

            if upcoming_ipos:
                for ipo in upcoming_ipos[:10]:
                    card = self.create_ipo_card(ipo)
                    upcoming_layout.addWidget(card)
            else:
                no_data = QLabel("近期无新股申购安排")
                no_data.setAlignment(Qt.AlignCenter)
                no_data.setStyleSheet("color: gray; padding: 20px;")
                upcoming_layout.addWidget(no_data)

            self.scroll_layout.addWidget(upcoming_group)
            self.scroll_layout.addStretch()
            self.status_label.setText("✅ 数据加载完成")

        except Exception as e:
            self.status_label.setText(f"⚠️ 获取数据异常: {str(e)}，展示本地缓存")
            print(f"IPO窗口刷新异常:{e}")

        finally:
            self.refresh_button.setEnabled(True)

    def _group_style(self, color):
        """组样式"""
        return f"""
            QGroupBox {{
                font-size: 16px;
                font-weight: bold;
                border: 2px solid {color};
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 10px;
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
                color: {color};
            }}
        """

    def create_ipo_card(self, ipo):
        """创建IPO卡片 - 通过代码识别板块"""
        frame = QFrame()
        frame.setFrameShape(QFrame.StyledPanel)
        frame.setStyleSheet("""
            QFrame {
                background: #fafafa;
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin: 5px;
            }
        """)

        layout = QVBoxLayout(frame)

        # 第一行：名称 + 板块标签
        top_layout = QHBoxLayout()

        name_label = QLabel(f"{ipo.get('name', '')} ({ipo.get('code', '')})")
        name_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #333;")
        top_layout.addWidget(name_label)

        top_layout.addStretch()

        # 根据代码获取板块
        board = self._code_to_board(ipo.get("code", ""))
        board_color = self._get_board_color(board)
        board_label = QLabel(f" {board} ")
        board_label.setStyleSheet(f"""
            QLabel {{
                background: {board_color};
                color: white;
                border-radius: 3px;
                padding: 3px 8px;
                font-size: 11px;
                font-weight: bold;
            }}
        """)
        top_layout.addWidget(board_label)

        layout.addLayout(top_layout)

        # 信息
        info_text = ""
        price = ipo.get('price')
        pe = ipo.get('pe')
        date = ipo.get('date')
        if price:
            info_text += f"发行价: ¥{price:.2f}  "
        if pe:
            info_text += f"市盈率: {pe:.2f}  "
        if date:
            info_text += f"申购日期: {date}"

        if info_text:
            info_label = QLabel(info_text)
            info_label.setStyleSheet("font-size: 12px; color: #666;")
            layout.addWidget(info_label)

        # 行业
        industry = ipo.get('industry')
        if industry:
            industry_label = QLabel(f"行业: {industry}")
            industry_label.setStyleSheet("font-size: 11px; color: #999;")
            layout.addWidget(industry_label)

        return frame

    def _get_board_color(self, board):
        """获取板块颜色"""
        colors = {
            '科创板': '#9c27b0',
            '创业板': '#ff9800',
            '沪市主板': '#f44336',
            '深市主板': '#2196f3',
            '北交所': '#4caf50',
        }
        return colors.get(board, '#607d8b')
