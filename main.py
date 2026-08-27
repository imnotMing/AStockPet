#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import time
import os
from PySide6.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PySide6.QtGui import QAction

from core.database import Database
from core.market import MarketManager
from core.watcher import MarketWorker
from core.alert_system import AlertSystem
from pet.pet_window import PetWindow
from ui.settings_window import SettingsWindow


class AStockPet:
    def __init__(self):
        self.db = Database()
        self.market = MarketManager()
        self.alert_system = AlertSystem(self.db)

        self.pet = PetWindow(asset_path="assets/pets/cat", scale=1.0)
        self.settings_window = SettingsWindow(self.db)

        self.worker = None

        self.pet.stock_added.connect(self.add_stock)
        self.pet.stock_removed.connect(self.remove_stock)
        self.alert_system.alert_triggered.connect(self.handle_alert)

        self.load_stocks()
        self.setup_tray()

    def add_stock(self, code, name):
        self.db.add_stock(code, name)
        self.db.update_stock_name(code, name)
        self.reload_stocks()

    def remove_stock(self, code):
        self.db.remove_stock(code)
        self.reload_stocks()

    def reload_stocks(self):
        stocks = self.db.get_stocks()
        codes = [s['code'] for s in stocks]
        self.start_worker(codes)

    def start_worker(self, codes):
        if self.worker:
            self.worker.stop()
        if not codes:
            return
        self.worker = MarketWorker(self.market, codes, interval=3)
        self.worker.quotes_updated.connect(self.update_quotes)
        self.worker.start()

    def load_stocks(self):
        stocks = self.db.get_stocks()
        codes = [s['code'] for s in stocks]
        if not codes:
            default_stocks = [
                ('688808', '联讯仪器'),
                ('688498', '源杰科技'),
                ('600519', '贵州茅台'),
                ('688256', '寒武纪'),
                ('688826', '频准激光'),
            ]
            for code, name in default_stocks:
                self.db.add_stock(code, name)
            stocks = self.db.get_stocks()
            codes = [s['code'] for s in stocks]

        for stock in stocks:
            self.pet.stock_list.addItem(f"{stock['name']} ({stock['code']})")

        self.start_worker(codes)

    def update_quotes(self, quotes):
        print(f"[{time.strftime('%H:%M:%S')}] 行情更新")
        self.pet.update_quotes(quotes)
        self.alert_system.check_alerts(quotes)
        valid = [q for q in quotes if 'error' not in q]
        if valid:
            print(f"  监控 {len(valid)} 只股票")

    def handle_alert(self, alert_data):
        self.pet.show_alert(alert_data['message'])

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon()
        self.tray_icon.setToolTip("AStockPet - 3秒刷新")

        menu = QMenu()

        show_action = QAction("显示桌宠", menu)
        show_action.triggered.connect(self.pet.show)
        menu.addAction(show_action)

        manage_action = QAction("股票管理", menu)
        manage_action.triggered.connect(self.pet.toggle_management_panel)
        menu.addAction(manage_action)

        menu.addSeparator()

        quit_action = QAction("退出", menu)
        quit_action.triggered.connect(self.quit)
        menu.addAction(quit_action)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()

    def quit(self):
        """完全退出程序"""
        print("正在退出...")

        # 停止行情线程
        if self.worker:
            self.worker.stop()

        # 停止桌宠行为
        if hasattr(self.pet, 'behavior'):
            self.pet.behavior.stop()

        # 隐藏托盘
        self.tray_icon.hide()

        # 关闭窗口
        self.pet.close()
        self.settings_window.close()

        # 强制结束进程
        os._exit(0)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("AStockPet")
    app.setQuitOnLastWindowClosed(False)

    program = AStockPet()

    screen = app.primaryScreen().geometry()
    program.pet.move(
        screen.width() - program.pet.width() - 50,
        screen.height() - program.pet.height() - 100
    )
    program.pet.show()

    print("✅ AStockPet 启动成功！")

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())