import json
from datetime import datetime, date
from pathlib import Path
from typing import List, Dict
import akshare as ak


class IPOCalendar:
    """新股申购日历 akshare版本（同花顺数据源）"""

    def __init__(self):
        self.cache_file = Path("ipo_cache.json")
        self.ipo_data = []
        self.load_cache()

    def load_cache(self):
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.ipo_data = data.get('ipo_list', [])
            except Exception:
                self.ipo_data = []

    def save_cache(self):
        data = {
            'ipo_list': self.ipo_data,
            'update_time': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        with open(self.cache_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def get_today_ipo(self) -> List[dict]:
        today_str = date.today().strftime('%Y-%m-%d')
        cache_today = [item for item in self.ipo_data if item.get("date") == today_str]
        if cache_today:
            return cache_today
        return self.fetch_ipo_data()

    def fetch_ipo_data(self) -> List[dict]:
        """调用 akshare 获取A股新股申购数据"""
        try:
            df = ak.stock_ipo_cninfo()
            parsed = []
            for _, row in df.iterrows():
                code = str(row.get("股票代码", ""))
                name = str(row.get("股票简称", ""))
                apply_date_raw = str(row.get("申购日期", ""))
                price = row.get("发行价", 0)
                pe = row.get("市盈率", 0)
                industry = str(row.get("行业", ""))

                if not apply_date_raw or apply_date_raw == "nan":
                    continue
                # akshare返回格式 "2026‑08‑28"
                try:
                    apply_dt = datetime.strptime(apply_date_raw, "%Y‑%m‑%d")
                    apply_date = apply_dt.strftime("%Y‑%m‑%d")
                except ValueError:
                    continue

                item = {
                    "code": code,
                    "name": name,
                    "date": apply_date,
                    "price": float(price) if price and price != "nan" else 0.0,
                    "pe": float(pe) if pe and pe != "nan" else 0.0,
                    "industry": industry if industry != "nan" else ""
                }
                parsed.append(item)

            self.ipo_data = parsed
            self.save_cache()
            today_str = date.today().strftime('%Y-%m-%d')
            return [x for x in parsed if x["date"] == today_str]

        except Exception as e:
            print(f"[IPO‑akshare异常] {e}，使用本地缓存数据")

        today_str = date.today().strftime('%Y-%m-%d')
        return [x for x in self.ipo_data if x.get("date") == today_str]

    def get_upcoming_ipo(self, days=7) -> List[dict]:
        today = date.today()
        res = []
        for item in self.ipo_data:
            d_str = item.get("date", "")
            try:
                d = datetime.strptime(d_str, "%Y‑%m‑%d").date()
                delta = (d - today).days
                if 0 <= delta <= days:
                    res.append(item)
            except Exception:
                continue
        return res

    def get_ipo_reminder(self) -> str:
        today_list = self.get_today_ipo()
        if len(today_list) > 0:
            return f"今日有 {len(today_list)} 只新股申购"
        return ""
