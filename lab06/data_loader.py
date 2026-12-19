# -*- coding: utf-8 -*-
"""实验6 数据处理 —— 数据读取公共函数。

把“读取 CSV + 去除空值”封装成两个函数，供要求 1~4 的脚本复用：
    load_raw_data()   -> 原样读取 CSV（6536 行）
    load_clean_data() -> dropna() 去掉含空值的记录并重置索引（6533 行）
"""

import pandas as pd

from config import DATA_PATH


def load_raw_data() -> pd.DataFrame:
    """读取原始“药品销售数据.csv”，不做任何清洗。"""
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"未找到数据文件：{DATA_PATH}")
    return pd.read_csv(DATA_PATH, encoding="utf-8")


def load_clean_data() -> pd.DataFrame:
    """读取数据并删除任意字段为空（NaN）的记录，返回清洗后的副本。"""
    df = load_raw_data()
    # dropna() 默认 how="any"：只要该行有一个字段为空就删除整行
    df = df.dropna().reset_index(drop=True)
    return df
