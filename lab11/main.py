# -*- coding: utf-8 -*-
"""实验11 一键运行入口：依次执行任务1 ~ 任务4。"""

from __future__ import annotations

from datetime import datetime

import task1_baseline
import task2_stealth
import task3_fingerprint
import task4_human_behavior
from browser_utils import capture_log
from config import OUTPUT_DIR, ensure_dirs

TASKS = [
    ("任务1  反爬检测原理分析与未隐身基线", task1_baseline),
    ("任务2  playwright-stealth 配置与隐身对比", task2_stealth),
    ("任务3  浏览器指纹与请求头伪装", task3_fingerprint),
    ("任务4  随机延时、人类行为与综合隐身实践", task4_human_behavior),
]


def main() -> None:
    ensure_dirs()
    with capture_log("run_all.txt"):
        print("实验11  Playwright 综合实践三：反爬隐身与指纹伪装 —— 一键运行")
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
