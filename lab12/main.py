# -*- coding: utf-8 -*-
"""实验12 一键运行入口：依次执行任务1 ~ 任务4。"""

from __future__ import annotations

from datetime import datetime

import task1_pagination_quotes
import task2_infinite_scroll
import task3_login_cookie
import task4_books_crawler
from browser_utils import capture_log
from config import OUTPUT_DIR, ensure_dirs

TASKS = [
    ("任务1  分页翻页爬取（点击 Next 与 URL 规律）", task1_pagination_quotes),
    ("任务2  无限滚动加载爬取", task2_infinite_scroll),
    ("任务3  登录操作与 Cookie 保存复用", task3_login_cookie),
    ("任务4  综合项目：登录态分页采集新书列表", task4_books_crawler),
]


def main() -> None:
    ensure_dirs()
    with capture_log("run_all.txt"):
        print("实验12  Playwright 综合实践四：分页、滚动加载与 Cookie 持久化 —— 一键运行")
        print(f"运行时间：{datetime.now():%Y-%m-%d %H:%M:%S}")
        summaries = []
        for index, (name, module) in enumerate(TASKS, 1):
            print("\n" + "#" * 70)
            print(f"# [{index}/{len(TASKS)}] {name}")
            print("#" * 70)
            with capture_log(f"run_task{index}.txt"):
                summary = module.run()
            summaries.append((name, summary))

        lines = ["", "=" * 66, "运行汇总", "=" * 66]
        for name, summary in summaries:
            lines.append(f"{name}：{summary}")
        lines.append("=" * 66)
        lines.append("全部 4 个任务执行完成，退出状态：成功")
        text = "\n".join(lines)
        print("\n" + text)
        (OUTPUT_DIR / "run_summary.txt").write_text(text.strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
