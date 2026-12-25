# -*- coding: utf-8 -*-
"""实验11 反爬隐身与指纹伪装 —— 全局配置。"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = BASE_DIR / "images"

BROWSERS_PATH = os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or r"D:\ms-playwright"
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = BROWSERS_PATH

# 目标检测站与数据采集站
BOT_URL = "https://bot.sannysoft.com/"
QUOTES_URL = "https://quotes.toscrape.com/"
BAIDU_URL = "https://www.baidu.com"

# 统一的浏览器指纹参数（UA 与 Chromium 161 实际版本保持一致）
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/161.0.0.0 Safari/537.36"
)
LOCALE = "zh-CN"
LANGUAGES = ("zh-CN", "zh")
VIEWPORT = {"width": 1920, "height": 1080}
SCREEN = {"width": 1920, "height": 1080}
TIMEZONE = "Asia/Shanghai"
EXTRA_HEADERS = {
    "Accept-Language": "zh-CN,zh;q=0.9",
    "Referer": "https://www.baidu.com/",
}

NAV_TIMEOUT = 90_000
WAIT_TIMEOUT = 45_000
CSV_ENCODING = "utf-8-sig"


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
