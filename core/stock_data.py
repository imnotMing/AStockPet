#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
股票数据库 - 支持打包后运行
"""

import json
import sys
import os
from pathlib import Path


class StockData:
    """股票数据库"""

    def __init__(self):
        # 处理打包后的路径
        if getattr(sys, 'frozen', False):
            # 打包后：从sys._MEIPASS读取
            base_dir = sys._MEIPASS
        else:
            # 开发环境：当前目录
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

        self.cache_file = Path(base_dir) / "stock_list.json"
        self.stocks = []
        self.stock_dict = {}
        self.name_dict = {}
        self.pinyin_dict = {}
        self.pinyin_initial_dict = {}

        self.load_cache()
        self.build_index()

    def load_cache(self):
        """加载缓存"""
        if self.cache_file.exists():
            try:
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.stocks = data.get('stocks', [])
                    print(f"已加载 {len(self.stocks)} 只股票")
            except:
                self.stocks = []

    def save_cache(self):
        """保存缓存"""
        try:
            data = {'stocks': self.stocks}
            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except:
            pass

    def build_index(self):
        """构建索引"""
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

    def search(self, query, limit=10):
        """搜索股票"""
        if not query:
            return []

        query = query.strip()
        query_upper = query.upper()
        query_lower = query.lower()
        results = []

        # 代码精确匹配
        if query_upper in self.stock_dict:
            results.append({
                'code': query_upper,
                'name': self.stock_dict[query_upper],
                'match_type': '代码',
                'board': self.get_board_type(query_upper),
            })

        # 名称精确匹配
        if query in self.name_dict:
            code = self.name_dict[query]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': query,
                    'match_type': '名称',
                    'board': self.get_board_type(code),
                })

        # 名称包含匹配
        for stock in self.stocks:
            if query in stock.get('name', '') and len(results) < limit:
                if stock['code'] not in [r['code'] for r in results]:
                    results.append({
                        'code': stock['code'],
                        'name': stock['name'],
                        'match_type': '名称包含',
                        'board': self.get_board_type(stock['code']),
                    })

        # 代码前缀匹配
        for code, name in self.stock_dict.items():
            if code.startswith(query_upper) and len(results) < limit:
                if code not in [r['code'] for r in results]:
                    results.append({
                        'code': code,
                        'name': name,
                        'match_type': '代码前缀',
                        'board': self.get_board_type(code),
                    })

        # 拼音匹配
        if query_lower in self.pinyin_dict:
            code = self.pinyin_dict[query_lower]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': self.stock_dict.get(code, ''),
                    'match_type': '拼音',
                    'board': self.get_board_type(code),
                })

        # 拼音首字母匹配
        if query_lower in self.pinyin_initial_dict:
            code = self.pinyin_initial_dict[query_lower]
            if code not in [r['code'] for r in results]:
                results.append({
                    'code': code,
                    'name': self.stock_dict.get(code, ''),
                    'match_type': '首字母',
                    'board': self.get_board_type(code),
                })

        return results[:limit]

    def get_stock_info(self, query):
        results = self.search(query, limit=1)
        if results:
            return results[0]
        return None