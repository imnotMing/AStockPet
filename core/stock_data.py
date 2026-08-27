import requests
import json
from pathlib import Path


class StockData:
    """股票数据库 - 多接口联网搜索"""

    def __init__(self):
        self.cache_file = Path("stock_list.json")
        self.stocks = []
        self.stock_dict = {}
        self.name_dict = {}
        self.pinyin_dict = {}
        self.pinyin_initial_dict = {}

        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'Accept': '*/*',
        }

        self.load_cache()
        self.build_index()

    def load_cache(self):
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.stocks = data.get('stocks', [])
            except:
                self.stocks = []

    def save_cache(self):
        try:
            data = {'stocks': self.stocks}
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass

    def build_index(self):
        self.stock_dict = {}
        self.name_dict = {}
        self.pinyin_dict = {}
        self.pinyin_initial_dict = {}

        for stock in self.stocks:
            code = stock.get('code', '')
            name = stock.get('name', '')
            if code:
                self.stock_dict[code] = name
                self.name_dict[name] = code

                pinyin = self.get_pinyin(name)
                if pinyin:
                    self.pinyin_dict[pinyin] = code

                initials = self.get_pinyin_initial(name)
                if initials:
                    self.pinyin_initial_dict[initials] = code

    def get_pinyin(self, text):
        try:
            from pypinyin import pinyin, Style
            result = pinyin(text, style=Style.NORMAL)
            return ''.join([p[0] for p in result]).lower()
        except:
            return ""

    def get_pinyin_initial(self, text):
        try:
            from pypinyin import pinyin, Style
            result = pinyin(text, style=Style.FIRST_LETTER)
            return ''.join([p[0] for p in result]).lower()
        except:
            return ""

    def get_board_type(self, code):
        if code.startswith('688'):
            return '科创板'
        elif code.startswith('300') or code.startswith('301'):
            return '创业板'
        elif code.startswith('002'):
            return '深市主板'
        elif code.startswith('000') or code.startswith('001'):
            return '深市主板'
        elif code.startswith('600') or code.startswith('601') or code.startswith('603') or code.startswith('605'):
            return '沪市主板'
        elif code.startswith('8') or code.startswith('4'):
            return '北交所'
        return '其他'

    def search_online(self, query, limit=10):
        """在线搜索 - 尝试多个接口"""
        methods = [
            self._search_ths,
            self._search_eastmoney,
            self._search_sina,
            self._search_tencent,
        ]

        for method in methods:
            try:
                results = method(query, limit)
                if results:
                    return results
            except:
                continue

        return []

    def _search_ths(self, query, limit):
        """同花顺搜索"""
        try:
            url = "https://search.10jqka.com.cn/gateway/urp/v7/landing/getDataList"
            params = {
                'query': query,
                'type': 'stock',
                'page': '1',
                'size': str(limit),
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            data = response.json()

            results = []
            if data.get('data') and data['data'].get('list'):
                for item in data['data']['list']:
                    code = str(item.get('code', ''))
                    name = str(item.get('name', ''))

                    if code and name and len(code) == 6 and code.isdigit():
                        if any('\u4e00' <= ch <= '\u9fff' for ch in name):
                            results.append({
                                'code': code,
                                'name': name,
                                'match_type': '在线',
                                'board': self.get_board_type(code),
                            })
                            if len(results) >= limit:
                                break
            return results
        except:
            return []

    def _search_eastmoney(self, query, limit):
        """东方财富搜索"""
        try:
            url = "https://searchapi.eastmoney.com/api/suggest/get"
            params = {
                'input': query,
                'type': '14',
                'token': 'D43BF722C8E33BDC906FB84D85E326E8',
                'count': str(limit),
            }

            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            data = response.json()

            results = []
            if data.get('QuotationCodeTable') and data['QuotationCodeTable'].get('Data'):
                for item in data['QuotationCodeTable']['Data']:
                    code = str(item.get('Code', ''))
                    name = str(item.get('Name', ''))

                    if code and name and len(code) == 6 and code.isdigit():
                        if any('\u4e00' <= ch <= '\u9fff' for ch in name):
                            results.append({
                                'code': code,
                                'name': name,
                                'match_type': '在线',
                                'board': self.get_board_type(code),
                            })
                            if len(results) >= limit:
                                break
            return results
        except:
            return []

    def _search_sina(self, query, limit):
        """新浪搜索"""
        try:
            url = f"https://suggest3.sinajs.cn/suggest/type=11,12,13,14,15&key={query}"
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'gbk'
            text = response.text

            results = []
            if '=' in text:
                data_part = text.split('=', 1)[1].strip().strip(';').strip('"')
                if data_part:
                    items = data_part.split(',')
                    for item in items:
                        parts = item.split('_')
                        if len(parts) >= 2:
                            code = parts[0].strip()
                            name = parts[1].strip()

                            if code and name and len(code) == 6 and code.isdigit():
                                if any('\u4e00' <= ch <= '\u9fff' for ch in name):
                                    results.append({
                                        'code': code,
                                        'name': name,
                                        'match_type': '在线',
                                        'board': self.get_board_type(code),
                                    })
                                    if len(results) >= limit:
                                        break
            return results
        except:
            return []

    def _search_tencent(self, query, limit):
        """腾讯搜索"""
        try:
            url = "https://smartbox.gtimg.cn/s3/"
            full_url = f"{url}?v=2&q={requests.utils.quote(query)}&t=all"

            response = requests.get(full_url, headers=self.headers, timeout=10)
            content = response.content
            text = content.decode('gbk', errors='ignore')

            results = []
            if '=' in text:
                data_str = text.split('=', 1)[1].strip().strip('"')
                items = data_str.split('^')

                for item in items:
                    if not item:
                        continue
                    parts = item.split('~')
                    if len(parts) >= 3:
                        code = parts[1].strip()
                        name = parts[2].strip()

                        if (code and name and len(code) == 6 and code.isdigit() and
                                any('\u4e00' <= ch <= '\u9fff' for ch in name) and
                                not name.startswith(('基金', '债券', 'ETF', 'LOF'))):

                            results.append({
                                'code': code,
                                'name': name,
                                'match_type': '在线',
                                'board': self.get_board_type(code),
                            })
                            if len(results) >= limit:
                                break
            return results
        except:
            return []

    def search(self, query, limit=10):
        """搜索股票"""
        if not query:
            return []

        query = query.strip()
        query_upper = query.upper()
        query_lower = query.lower()
        results = []

        # 本地搜索
        if query_upper in self.stock_dict:
            results.append({
                'code': query_upper,
                'name': self.stock_dict[query_upper],
                'match_type': '代码',
                'board': self.get_board_type(query_upper),
            })

        if query in self.name_dict:
            code = self.name_dict[query]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': query,
                    'match_type': '名称',
                    'board': self.get_board_type(code),
                })

        for stock in self.stocks:
            if query in stock.get('name', '') and len(results) < limit:
                if stock['code'] not in [r['code'] for r in results]:
                    results.append({
                        'code': stock['code'],
                        'name': stock['name'],
                        'match_type': '本地',
                        'board': self.get_board_type(stock['code']),
                    })

        if query_lower in self.pinyin_dict:
            code = self.pinyin_dict[query_lower]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': self.stock_dict.get(code, ''),
                    'match_type': '拼音',
                    'board': self.get_board_type(code),
                })

        if query_lower in self.pinyin_initial_dict:
            code = self.pinyin_initial_dict[query_lower]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': self.stock_dict.get(code, ''),
                    'match_type': '首字母',
                    'board': self.get_board_type(code),
                })

        # 在线搜索
        if len(results) < limit:
            online_results = self.search_online(query, limit - len(results))

            for online in online_results:
                if online['code'] not in [r['code'] for r in results]:
                    results.append(online)
                    self.stocks.append({'code': online['code'], 'name': online['name']})

            if online_results:
                self.build_index()
                self.save_cache()

        return results[:limit]

    def get_stock_info(self, query):
        results = self.search(query, limit=1)
        if results:
            return results[0]
        return None