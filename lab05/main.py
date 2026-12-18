# -*- coding: utf-8 -*-
"""
实验5 一键运行入口（PyCharm 中右键 Run 'main' 即可）

依次运行两个爬虫：
    1) scrapy crawl shell      -> output/fangke.csv   案例1 贝壳网房源
    2) scrapy crawl gushiwen   -> output/tangshi.csv  案例2 古诗文网唐诗三百首

也可以只运行指定爬虫：
    python main.py shell
    python main.py gushiwen
"""

import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SPIDERS = {
    "shell": "案例1 贝壳网房源信息爬取 -> output/fangke.csv",
    "gushiwen": "案例2 古诗文网唐诗三百首爬取 -> output/tangshi.csv",
}


def run_spider(name: str) -> int:
    print(f"\n{'=' * 70}\n>>> scrapy crawl {name}   （{SPIDERS[name]}）\n{'=' * 70}", flush=True)
    cmd = [sys.executable, "-m", "scrapy", "crawl", name]
    return subprocess.run(cmd, cwd=BASE_DIR).returncode


def main() -> int:
    names = sys.argv[1:] or list(SPIDERS.keys())
    for name in names:
        if name not in SPIDERS:
            print(f"未知爬虫：{name}，可选：{', '.join(SPIDERS)}")
            return 2
    codes = [run_spider(n) for n in names]
    return 0 if all(c == 0 for c in codes) else 1


if __name__ == "__main__":
    sys.exit(main())
