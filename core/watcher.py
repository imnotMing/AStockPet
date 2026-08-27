from PySide6.QtCore import QThread, Signal
import time


class MarketWorker(QThread):
    """行情监控线程 - 3秒刷新"""

    quotes_updated = Signal(list)

    def __init__(self, market, codes, interval=3):  # 默认3秒
        super().__init__()
        self.market = market
        self.codes = codes
        self.interval = interval
        self.running = True

    def run(self):
        while self.running:
            try:
                # 获取行情
                quotes = self.market.get_quotes(self.codes)
                self.quotes_updated.emit(quotes)
            except Exception as e:
                print(f"行情获取失败: {e}")

            # 等待3秒后再次获取
            time.sleep(self.interval)

    def stop(self):
        self.running = False
        self.wait()