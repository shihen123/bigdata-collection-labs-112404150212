# -*- coding: utf-8 -*-
"""实验8 Playwright 综合实践二：元素定位、交互与动态数据抓取 —— 全局配置。

集中管理路径、站点地址、超时与浏览器内核目录；所有任务脚本共享本配置。
"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = BASE_DIR / "images"
FORM_PAGE = BASE_DIR / "form_demo.html"

# 与安装时保持一致，避免 launch() 找不到内核
BROWSERS_PATH = os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or r"D:\ms-playwright"
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = BROWSERS_PATH

# 目标站点
BAIDU_URL = "https://www.baidu.com"
IMAGE_SEARCH_URL = "https://image.baidu.com/search/index?tn=baiduimage&word=风景"
MOVIE_URL = "https://ssr1.scrape.center/"

# 浏览器上下文参数
LOCALE = "zh-CN"
VIEWPORT = {"width": 1440, "height": 900}
NAV_TIMEOUT = 60_000
WAIT_TIMEOUT = 45_000

# CSV 使用带 BOM 的 UTF-8，Excel 打开中文不乱码
CSV_ENCODING = "utf-8-sig"


def ensure_dirs() -> None:
    """确保 output/ 与 images/ 目录存在。"""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
