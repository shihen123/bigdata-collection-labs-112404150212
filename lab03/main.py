# -*- coding: utf-8 -*-
"""
实验3 MySQL 数据存储1 —— PyCharm 一键运行入口

用法：
    python main.py            # 依次执行：数据库状态检查 -> 7.2 info 表演示 -> 案例1 豆瓣图书 -> 案例2 安居客二手房
    python main.py check      # 只查看 MySQL/PyMySQL 连接与数据表状态
    python main.py info       # 只执行教材 7.2：建库 spider、建表 info、Python 新增数据
    python main.py douban     # 只执行案例1：豆瓣图书 -> bookinfo
    python main.py anjuke     # 只执行案例2：安居客二手房 -> houseinfo
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import case1_douban_books
import case2_anjuke_houses
import check_db
import demo_7_2_info

BANNER = "=" * 74

TASKS = {
    "check": ("数据库状态检查", check_db.main),
    "info": ("教材 7.2 建库/建表/新增数据", demo_7_2_info.main),
    "douban": ("案例1 豆瓣图书爬取入库", case1_douban_books.main),
    "anjuke": ("案例2 安居客二手房爬取入库", case2_anjuke_houses.main),
}


def main():
    names = sys.argv[1:] or ["check", "info", "douban", "anjuke"]
    for name in names:
        if name not in TASKS:
            print(f"未知任务：{name}，可选：{', '.join(TASKS)}")
            return 2
    for name in names:
        title, func = TASKS[name]
        print(f"\n{BANNER}\n>>> 任务 [{name}] {title}\n{BANNER}", flush=True)
        code = func()
        if code not in (0, None):
            print(f"[中止] 任务 {name} 执行失败（返回码 {code}）")
            return code
    print("\n" + BANNER)
    print("全部任务执行完成。数据表：spider.info / spider.bookinfo / spider.houseinfo")
    print(BANNER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
