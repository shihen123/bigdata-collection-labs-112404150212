# -*- coding: utf-8 -*-
"""实验8 一键运行入口：依次执行任务1 ~ 任务4。"""

from __future__ import annotations

from datetime import datetime

import task1_locators
import task2_extract
import task3_form_interact
import task4_dynamic_scrape
from browser_utils import capture_log
from config import OUTPUT_DIR, ensure_dirs

TASKS = [
    ("任务1  Locator 定位器专项练习", task1_locators),
    ("任务2  内容提取专项练习", task2_extract),
    ("任务3  页面交互操作练习", task3_form_interact),
    ("任务4  动态 JS 渲染页面爬取与 CSV 保存", task4_dynamic_scrape),
]


def main() -> None:
    ensure_dirs()
    with capture_log("run_all.txt"):
        print("实验8  Playwright 综合实践二：元素定位、交互与动态数据抓取 —— 一键运行")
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
