# -*- coding: utf-8 -*-
"""实验7 一键运行入口：依次执行任务1 ~ 任务6。

用法：
    python main.py

完整控制台输出写入 output/run_all.txt，末尾的汇总同时写入
output/run_summary.txt，便于在报告中引用。
"""

from __future__ import annotations

from datetime import datetime

import task1_install_check
import task2_visit_page
import task3_headless_compare
import task4_screenshot_info
import task5_context_isolation
import task6_shanghairanking
from browser_utils import capture_log
from config import OUTPUT_DIR, ensure_dirs

TASKS = [
    ("任务1  Playwright 安装与内核检查", task1_install_check),
    ("任务2  启动浏览器并访问页面", task2_visit_page),
    ("任务3  无头模式与有头模式对比", task3_headless_compare),
    ("任务4  页面截图与页面信息获取", task4_screenshot_info),
    ("任务5  浏览器上下文隔离验证", task5_context_isolation),
    ("任务6  软科中国大学排名采集", task6_shanghairanking),
]


def main() -> None:
    ensure_dirs()
    with capture_log("run_all.txt"):
        print("实验7  Playwright 实践（一）基础操作 —— 一键运行全部任务")
        print(f"运行时间：{datetime.now():%Y-%m-%d %H:%M:%S}")

        summaries = []
        for index, (name, module) in enumerate(TASKS, 1):
            print("\n" + "#" * 70)
            print(f"# [{index}/{len(TASKS)}] {name}")
            print("#" * 70)
            # 同时写入单个任务的 output/run_taskN.txt 与总日志 output/run_all.txt
            with capture_log(f"run_task{index}.txt"):
                summary = module.run()
            summaries.append((name, summary))

        lines = ["", "=" * 66, "运行汇总", "=" * 66]
        for name, summary in summaries:
            lines.append(f"{name}：{summary}")
        lines.append("=" * 66)
        lines.append("全部 6 个任务执行完成，退出状态：成功")
        text = "\n".join(lines)
        print("\n" + text)
        (OUTPUT_DIR / "run_summary.txt").write_text(text.strip() + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
