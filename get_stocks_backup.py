#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
备用方案：使用akshare获取真实数据
"""

import json


def get_stocks_akshare():
    """使用akshare获取"""
    try:
        import akshare as ak

        print("正在使用akshare获取A股数据...")

        # 获取所有A股
        df = ak.stock_info_a_code_name()

        stocks = []
        for _, row in df.iterrows():
            stocks.append({
                'code': str(row['code']),
                'name': str(row['name'])
            })

        # 保存
        data = {'stocks': stocks}
        with open('stock_list.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        print(f"✅ 获取 {len(stocks)} 只A股")
        return True

    except ImportError:
        print("需要安装akshare: pip install akshare")
        return False
    except Exception as e:
        print(f"获取失败: {e}")
        return False


if __name__ == "__main__":
    get_stocks_akshare()