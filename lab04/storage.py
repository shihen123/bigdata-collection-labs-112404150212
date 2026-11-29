# -*- coding: utf-8 -*-
"""实验4 数据存储 —— 把二维列表写入 CSV
两个案例共用的存储函数，编码用 utf-8-sig，Windows 下 Excel 打开不乱码。
"""

from __future__ import annotations

import csv
import os

from driver_utils import OUTPUT_DIR


def save_csv(rows, filename: str, header=None) -> str:
    """把 rows 写入 output/<filename>，返回文件路径。"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, filename)
    # newline="" 交给 csv 模块处理换行；utf-8-sig 让 Excel 正确识别中文
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if header:
            writer.writerow(header)
        writer.writerows(rows)
    print(f"   共写入 {len(rows)} 条数据 -> output/{filename}")
    return path
