# -*- coding: utf-8 -*-
"""任务2：playwright-stealth 配置与隐身前后对比。

使用 playwright-stealth 2.x 的 Stealth 类，通过 stealth.use_sync(sync_playwright())
包裹整个 Playwright 上下文管理器；在同一有头环境下分别采集基线与隐身结果。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

from browser_utils import (
    banner,
    bot_info,
    goto_bot,
    parse_bot_tables,
    save_csv,
    summarize_rows,
)
from config import IMAGE_DIR, LANGUAGES, LOCALE, VIEWPORT


def probe_baseline():
    """未隐身基线：直接启动 Chromium，访问检测页。"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(locale=LOCALE, viewport=VIEWPORT)
        page = context.new_page()
        goto_bot(page)
        info = bot_info(page)
        rows = parse_bot_tables(page)
        browser.close()
    return info, rows


def probe_stealth():
    """隐身阶段：用 Stealth(...).use_sync(...) 包裹 sync_playwright()。"""
    stealth = Stealth(navigator_languages_override=LANGUAGES)
    with stealth.use_sync(sync_playwright()) as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(locale=LOCALE, viewport=VIEWPORT)
        page = context.new_page()
        goto_bot(page)
        info = bot_info(page)
        rows = parse_bot_tables(page)
        page.locator("table").first.screenshot(
            path=str(IMAGE_DIR / "05_task2_bot_stealth.png")
        )
        browser.close()
    return info, rows


def brief(stage: str, info: dict, rows: list[dict]) -> list[object]:
    """打印并返回一个阶段的对比行。"""
    stats = summarize_rows(rows)
    main, scan = stats["主检测表"], stats["指纹扫描"]
    print(f"\n--- {stage} ---")
    print(f"navigator.webdriver：{info['webdriver']}；"
          f"hasOwnProperty('webdriver')：{info['hasOwnWebdriver']}")
    print(f"languages：{info['languages']}；User-Agent：{info['userAgent']}")
    print(f"主检测表：通过 {main['通过']} / 失败 {main['失败']} / 警告 {main['警告']}")
    for r in rows:
        if r["table"] == "主检测表" and r["status"] != "通过":
            print(f"  失败项：{r['test']} -> {r['result']}")
    print(f"指纹扫描：通过 {scan['通过']} / 失败 {scan['失败']} / 警告 {scan['警告']}")
    ok = main["失败"] == 0 and scan["失败"] == 0 and not info["webdriver"]
    return [
        stage,
        info["webdriver"],
        info["hasOwnWebdriver"],
        "/".join(info["languages"]),
        info["userAgent"],
        main["通过"],
        main["失败"],
        scan["通过"],
        scan["失败"],
        scan["警告"],
        "通过" if ok else "未通过",
    ]


def run() -> str:
    banner("任务2  playwright-stealth 配置与隐身前后对比")
    print("阶段1：未隐身基线（headless=False）")
    base_info, base_rows = probe_baseline()
    base_line = brief("未隐身基线", base_info, base_rows)

    print("\n阶段2：Stealth(navigator_languages_override=('zh-CN','zh')) 隐身")
    stealth_info, stealth_rows = probe_stealth()
    stealth_line = brief("Stealth 隐身", stealth_info, stealth_rows)

    header = ["阶段", "navigator.webdriver", "hasOwnProperty", "languages",
              "User-Agent", "主检测通过", "主检测失败", "指纹扫描通过",
              "指纹扫描失败", "指纹扫描警告", "判定"]
    save_csv("task2_compare.csv", header, [base_line, stealth_line])

    print("\n隐身前后对比汇总：")
    print(f"  webdriver：{base_info['webdriver']} -> {stealth_info['webdriver']}")
    print(f"  主检测失败：{base_line[6]} -> {stealth_line[6]}；"
          f"指纹扫描失败：{base_line[8]} -> {stealth_line[8]}")
    print(f"  基线判定：{base_line[10]}；Stealth 判定：{stealth_line[10]}")
    return (f"隐身前后对比：webdriver {base_info['webdriver']}→{stealth_info['webdriver']}，"
            f"主检测失败 {base_line[6]}→{stealth_line[6]} 项，"
            f"Stealth 判定{stealth_line[10]}")


if __name__ == "__main__":
    run()
