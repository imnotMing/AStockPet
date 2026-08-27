import requests


class MarketManager:
    """行情管理器"""

    URL = "https://qt.gtimg.cn/q={}"

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    @staticmethod
    def format_code(code):
        code = code.strip()
        if code.startswith(('6', '68', '9', '5')):
            return "sh" + code
        return "sz" + code

    def get_quotes(self, codes):
        results = []

        for code in codes:
            try:
                symbol = self.format_code(code)
                response = self.session.get(self.URL.format(symbol), timeout=5)
                response.encoding = "gbk"
                text = response.text

                if '"' in text:
                    data = text.split('"')[1].split("~")
                    if len(data) > 40:
                        price = float(data[3]) if data[3] else 0
                        prev_close = float(data[4]) if data[4] else 0
                        change = price - prev_close
                        change_percent = (change / prev_close * 100) if prev_close else 0

                        results.append({
                            'code': code,
                            'name': data[1],
                            'price': price,
                            'previous_close': prev_close,
                            'change': change,
                            'change_percent': change_percent,
                            'high': float(data[33]) if data[33] else 0,
                            'low': float(data[34]) if data[34] else 0,
                            'open': float(data[5]) if data[5] else 0,
                            'volume': float(data[6]) if data[6] else 0,
                        })
                    else:
                        results.append({'code': code, 'error': '数据不完整'})
                else:
                    results.append({'code': code, 'error': '格式错误'})

            except Exception as e:
                results.append({'code': code, 'error': str(e)})

        return results