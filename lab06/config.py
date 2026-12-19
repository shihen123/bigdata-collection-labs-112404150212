# -*- coding: utf-8 -*-
"""实验6 数据处理 —— 全局配置（路径与常量）。

所有脚本都通过本模块定位数据文件与输出目录，保证在 PyCharm 中
无论当前工作目录是哪一级，都能找到 lab06/data/药品销售数据.csv。
"""

from pathlib import Path

# lab06/ 目录（本文件所在目录）
BASE_DIR = Path(__file__).resolve().parent

# 输入数据：优先使用项目内 lab06/data/，若不存在则回退到仓库根目录的原始文件
DATA_PATH = BASE_DIR / "data" / "药品销售数据.csv"
if not DATA_PATH.exists():
    DATA_PATH = BASE_DIR.parent / "药品销售数据.csv"

# 输出目录
OUTPUT_DIR = BASE_DIR / "output"

# 数据列名（与 CSV 表头保持一致）
COL_TIME = "购药时间"
COL_BUYER = "购买人编号"
COL_CODE = "商品编码"
COL_NAME = "商品名称"
COL_QTY = "销售数量"
COL_RECEIVABLE = "应收金额"
COL_PAID = "实收金额"
COL_UNIT_PRICE = "单价"
COL_DISCOUNT = "折扣"

TEXT_COLS = [COL_TIME, COL_NAME]
NUMERIC_COLS = [COL_BUYER, COL_CODE, COL_QTY, COL_RECEIVABLE, COL_PAID]

# 控制台/CSV 输出统一使用 UTF-8-SIG，避免 Windows 下 Excel 打开中文乱码
CSV_ENCODING = "utf-8-sig"


def ensure_output_dir() -> Path:
    """确保 output/ 目录存在并返回其路径。"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUTPUT_DIR
