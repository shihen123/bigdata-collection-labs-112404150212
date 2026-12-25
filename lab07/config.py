# -*- coding: utf-8 -*-
"""实验7 Playwright 实践（一）基础操作 —— 全局配置。

集中管理路径、目标站点、超时时间与浏览器内核目录。所有任务脚本都从
本模块读取配置，保证在 PyCharm 或命令行任意工作目录下都能正确运行。
"""

from __future__ import annotations

import os
from pathlib import Path

# lab07/ 目录（本文件所在目录）
BASE_DIR = Path(__file__).resolve().parent

# 输出与截图目录
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = BASE_DIR / "images"

# Playwright 浏览器内核目录：安装时使用 PLAYWRIGHT_BROWSERS_PATH=D:\ms-playwright
# 运行脚本前必须保证该环境变量与安装时一致，否则 launch() 会报找不到可执行文件。
BROWSERS_PATH = os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or r"D:\ms-playwright"
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = BROWSERS_PATH

# 目标站点
BAIDU_URL = "https://www.baidu.com"
RANKING_URL = "https://www.shanghairanking.cn/rankings/bcur/{year}"
RANKING_YEARS = list(range(2020, 2027))   # 2020 ~ 2026 共 7 个年度
FOCUS_YEAR = 2026                         # 实验指导书重点年度
TOP_N = 10                                # 主榜前 10 名

# 浏览器上下文参数
LOCALE = "zh-CN"
VIEWPORT = {"width": 1440, "height": 900}
NAV_TIMEOUT = 45_000       # 页面导航超时（毫秒）
WAIT_TIMEOUT = 30_000      # 元素 / 函数等待超时（毫秒）

# 输出编码：带 BOM 的 UTF-8，Excel 打开中文不乱码
CSV_ENCODING = "utf-8-sig"

# 实验指导书表4 给出的 2026 主榜前 10 名，用于运行结果交叉核对
EXPECTED_2026_TOP10 = [
    "清华大学", "北京大学", "浙江大学", "上海交通大学", "复旦大学",
    "南京大学", "中国科学技术大学", "武汉大学", "华中科技大学", "西安交通大学",
]


def ensure_dirs() -> None:
    """确保 output/ 与 images/ 目录存在。"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
