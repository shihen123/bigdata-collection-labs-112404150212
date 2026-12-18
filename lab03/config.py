# -*- coding: utf-8 -*-
"""
实验3 MySQL 数据存储1 —— 全局配置

数据库连接参数优先读取环境变量，未设置时使用本机实验环境默认值：
    LAB3_DB_HOST / LAB3_DB_PORT / LAB3_DB_USER / LAB3_DB_PASSWORD
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# ---------------- MySQL 连接配置 ----------------
DB_NAME = "spider"                     # 实验要求的数据库名
DB_CONFIG = {
    "host": os.getenv("LAB3_DB_HOST", "127.0.0.1"),
    "port": int(os.getenv("LAB3_DB_PORT", "3306")),
    "user": os.getenv("LAB3_DB_USER", "root"),
    "password": os.getenv("LAB3_DB_PASSWORD", "123456"),
    "charset": "utf8mb4",
    "autocommit": False,               # 显式 commit()，异常时 rollback()
}

# ---------------- 爬虫请求配置 ----------------
DOUBAN_URL = "http://www.bspider.top/doubanbook/"   # 案例1：豆瓣图书-新书速递（教学镜像）
ANJUKE_URL = "http://www.bspider.top/anjuke/"       # 案例2：安居客重庆二手房（教学镜像）

# 站点会检测默认的爬虫 UA，统一使用浏览器 User-Agent
HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

REQUEST_TIMEOUT = 60                   # 站点经代理偶发慢响应
MAX_RETRIES = 3                        # 失败重试次数
ANJUKE_MAX_PAGES = 10                  # 实测有效分页 ?page=1 ~ ?page=10（每页 60 条）
