# -*- coding: utf-8 -*-
"""实验12 分页、滚动加载与 Cookie 持久化 —— 全局配置。"""

from __future__ import annotations

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
IMAGE_DIR = BASE_DIR / "images"

BROWSERS_PATH = os.environ.get("PLAYWRIGHT_BROWSERS_PATH") or r"D:\ms-playwright"
os.environ["PLAYWRIGHT_BROWSERS_PATH"] = BROWSERS_PATH

# 公开练习站与教学登录平台
QUOTES_BASE = "https://quotes.toscrape.com"
QUOTES_SCROLL = "https://quotes.toscrape.com/scroll"
TEACHING_BASE = "http://47.94.134.73"

# 教学平台演示账号（实验指导书公开账号，可用环境变量覆盖）
LAB_USER = os.environ.get("LAB12_USER", "abc01")
LAB_PASS = os.environ.get("LAB12_PASS", "123456")

# 登录态文件：等同凭据，已写入 .gitignore，不得提交到仓库
STATE_FILE = OUTPUT_DIR / "login_state.json"

LOCALE = "zh-CN"
LANGUAGES = ("zh-CN", "zh")
VIEWPORT = {"width": 1440, "height": 900}
NAV_TIMEOUT = 60_000
WAIT_TIMEOUT = 45_000
CSV_ENCODING = "utf-8-sig"


def ensure_dirs() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGE_DIR.mkdir(parents=True, exist_ok=True)
