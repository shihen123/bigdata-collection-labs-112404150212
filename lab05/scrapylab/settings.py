# -*- coding: utf-8 -*-
"""
实验5 Scrapy 框架实践 —— Scrapy 全局配置

重点配置说明：
- ROBOTSTXT_OBEY：目标站 robots.txt 对普通爬虫（User-agent: *）为 Allow: /，保持 True 即可
- DOWNLOAD_TIMEOUT / RETRY_*：目标站经 Cloudflare 代理，偶发 20~30s 慢响应，放宽超时并重试
- AUTOTHROTTLE：自适应限速，避免对教学站点造成压力
- ITEM_PIPELINES：启用 CsvPipeline，把数据写入 output/*.csv
"""

from pathlib import Path

BOT_NAME = "scrapylab"

SPIDER_MODULES = ["scrapylab.spiders"]
NEWSPIDER_MODULE = "scrapylab.spiders"

# --- 礼貌抓取与网络稳定性 -------------------------------------------------
ROBOTSTXT_OBEY = True                 # robots.txt：User-agent: * -> Allow: /
CONCURRENT_REQUESTS = 8               # 并发请求数
CONCURRENT_REQUESTS_PER_DOMAIN = 8
DOWNLOAD_DELAY = 0.3                  # 基础下载延迟（秒）
DOWNLOAD_DELAY_JITTER = 0.5       # 在 DOWNLOAD_DELAY 基础上 ±50% 随机抖动
DOWNLOAD_TIMEOUT = 45                 # 单请求超时（站点偶发慢响应）
RETRY_ENABLED = True
RETRY_TIMES = 3
RETRY_HTTP_CODES = [408, 429, 500, 502, 503, 504, 522, 524]

AUTOTHROTTLE_ENABLED = True           # 自动限速：根据响应延迟动态调整
AUTOTHROTTLE_START_DELAY = 0.3
AUTOTHROTTLE_MAX_DELAY = 15
AUTOTHROTTLE_TARGET_CONCURRENCY = 4.0
AUTOTHROTTLE_DEBUG = False

COOKIES_ENABLED = False

# 部分教学站点会校验浏览器 User-Agent
DEFAULT_REQUEST_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9",
}

# --- Item Pipeline：数据存储到 CSV ----------------------------------------
ITEM_PIPELINES = {
    "scrapylab.pipelines.CsvPipeline": 300,
}
OUTPUT_DIR = str(Path(__file__).resolve().parent.parent / "output")  # lab05/output

# --- 爬虫参数 --------------------------------------------------------------
# 房源列表共 100 个有效分页（/fangke/pg1 ~ /fangke/pg100，实测 1805 条）
FANGKE_MAX_PAGES = 100

# --- 日志 ------------------------------------------------------------------
LOG_LEVEL = "INFO"
FEED_EXPORT_ENCODING = "utf-8-sig"
