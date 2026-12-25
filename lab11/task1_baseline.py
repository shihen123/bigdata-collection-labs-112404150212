# -*- coding: utf-8 -*-
"""任务1：反爬检测原理分析与未隐身基线。

以有头模式（headless=False）直接访问 bot.sannysoft.com，读取
navigator.webdriver、User-Agent 与两张检测表的结果，保存基线 CSV 与截图。
"""

from __future__ import annotations

from browser_utils import (
    banner,
    bot_info,
    bot_session,
    goto_bot,
    parse_bot_tables,
    print_rows,
    save_csv,
    summarize_rows,
)
from config import IMAGE_DIR


def run() -> str:
    banner("任务1  反爬检测原理分析（未隐身基线访问 bot.sannysoft.com）")
    with bot_session(use_stealth=False, headless=False) as (_, _, page):
        goto_bot(page)
        info = bot_info(page)
        print(f"页面标题：{page.title()}")
        print(f"navigator.webdriver：{info['webdriver']}")
        print(f"User-Agent：{info['userAgent']}")
        print(f"语言：{info['language']} / {info['languages']}；平台：{info['platform']}")
        print(f"视口：{info['viewport']}；屏幕：{info['screen']}；插件数：{info['plugins']}")

        rows = parse_bot_tables(page)
        print_rows(rows, detail_table1=False)
        page.locator("table").first.screenshot(
            path=str(IMAGE_DIR / "02_task1_bot_baseline.png")
        )

    save_csv(
        "task1_baseline.csv",
        ["检测表", "检测项", "结果", "状态"],
        [[r["table"], r["test"], r["result"], r["status"]] for r in rows],
    )
    stats = summarize_rows(rows)
    main, scan = stats["主检测表"], stats["指纹扫描"]
    print(f"基线结论：navigator.webdriver = {info['webdriver']}，"
          f"主检测表失败 {main['失败']} 项，指纹扫描失败 {scan['失败']} 项")
    return (f"基线：navigator.webdriver={info['webdriver']}，主检测表 "
            f"{main['通过']}/{main['total']} 通过（失败 {main['失败']} 项），"
            f"指纹扫描失败 {scan['失败']} 项")


if __name__ == "__main__":
    run()
