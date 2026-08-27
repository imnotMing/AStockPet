import sqlite3
import json
from pathlib import Path


class Database:
    """数据库管理"""

    def __init__(self, db_path="astockpet.db"):
        self.db_path = Path(db_path)
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS stocks (
            code TEXT PRIMARY KEY,
            name TEXT DEFAULT '',
            enabled INTEGER DEFAULT 1
        )
        """)
        self.conn.commit()

    def get_stocks(self, enabled_only=True):
        cursor = self.conn.cursor()
        if enabled_only:
            cursor.execute("SELECT * FROM stocks WHERE enabled = 1")
        else:
            cursor.execute("SELECT * FROM stocks")
        return [dict(row) for row in cursor.fetchall()]

    def add_stock(self, code, name=""):
        cursor = self.conn.cursor()
        cursor.execute("""
        INSERT OR IGNORE INTO stocks (code, name, enabled) VALUES (?, ?, 1)
        """, (code, name))
        self.conn.commit()
        return cursor.rowcount > 0

    def remove_stock(self, code):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM stocks WHERE code=?", (code,))
        self.conn.commit()

    def update_stock_name(self, code, name):
        cursor = self.conn.cursor()
        cursor.execute("UPDATE stocks SET name=? WHERE code=?", (name, code))
        self.conn.commit()