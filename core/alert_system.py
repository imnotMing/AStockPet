from PySide6.QtCore import QObject, Signal


class AlertSystem(QObject):
    """预警系统"""

    alert_triggered = Signal(dict)

    def __init__(self, database):
        super().__init__()
        self.db = database

    def check_alerts(self, quotes):
        for quote in quotes:
            if 'error' in quote:
                continue