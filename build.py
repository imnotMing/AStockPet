#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""打包脚本"""

import os
import shutil


def build():
    print("=" * 60)
    print("开始打包 AStockPet")
    print("=" * 60)

    # 清理旧文件
    for folder in ['build', 'dist']:
        if os.path.exists(folder):
            shutil.rmtree(folder)
            print(f"已清理 {folder}")

    # 构建命令
    cmd = [
        'pyinstaller',
        '--noconfirm',
        '--clean',
        '--windowed',  # 无控制台窗口
        '--name=AStockPet',  # 程序名称
        '--onefile',  # 打包成单个exe
    ]

    # 如果有图标
    if os.path.exists('icon.ico'):
        cmd.append('--icon=icon.ico')

    # 添加数据文件
    if os.path.exists('stock_list.json'):
        cmd.append('--add-data=stock_list.json;.')

    # 主文件
    cmd.append('main.py')

    # 执行打包
    print("执行打包命令...")
    result = os.system(' '.join(cmd))

    if result == 0:
        print("\n" + "=" * 60)
        print("✅ 打包成功！")
        print(f"   可执行文件: dist/AStockPet.exe")
        print("=" * 60)
    else:
        print("\n❌ 打包失败")


if __name__ == "__main__":
    build()