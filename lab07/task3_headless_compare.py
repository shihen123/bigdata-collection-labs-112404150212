# -*- coding: utf-8 -*-
"""任务3  无头模式与有头模式对比。

对应实验要求3：用同一段代码分别以 headless=True / headless=False 运行，
记录启动并加载页面的耗时、页面标题与 URL，验证两种模式 API 行为一致，
差别只在是否显示浏览器窗口。结果写入 output/task3_compare.csv。
"""

from __future__ import annotations

import csv
import time

from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log, launch_browser
from config import BAIDU_URL, CSV_ENCODING, NAV_TIMEOUT, OUTPUT_DIR, ensure_dirs


def run_once(p, headless: bool) -> dict:
    """以指定模式启动浏览器、访问百度并返回计时与页面信息。"""
    label = "无头模式" if headless else "有头模式"
    start = time.perf_counter()
    browser = launch_browser(p, headless=headless)
    page = browser.new_page()
    page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
    title = page.title()
    url = page.url
    elapsed = time.perf_counter() - start
    version = browser.version
    browser.close()
    print(f"[{label}] headless={headless}")
    print(f"  是否显示窗口 : {'否，后台运行' if headless else '是，弹出浏览器窗口'}")
    print(f"  浏览器版本   : {version}")
    print(f"  页面标题     : {title}")
    print(f"  当前URL      : {url}")
    print(f"  启动并加载耗时: {elapsed:.2f} s")
    return {
        "模式": label,
        "headless": headless,
        "浏览器版本": version,
        "页面标题": title,
        "当前URL": url,
        "启动并加载耗时(s)": f"{elapsed:.2f}",
    }


def run() -> str:
    banner("任务3  无头模式与有头模式对比")

    with sync_playwright() as p:
        headless_row = run_once(p, headless=True)
        print()
        headed_row = run_once(p, headless=False)

    rows = [headless_row, headed_row]
    out_csv = OUTPUT_DIR / "task3_compare.csv"
    with open(out_csv, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    same = (
        headless_row["页面标题"] == headed_row["页面标题"]
        and headless_row["当前URL"] == headed_row["当前URL"]
    )
    print("\n对比结论：")
    print(f"  两种模式页面标题一致 : {headless_row['页面标题'] == headed_row['页面标题']}")
    print(f"  两种模式 URL 一致    : {headless_row['当前URL'] == headed_row['当前URL']}")
    print("  差异只在是否显示窗口、启动速度与资源占用，API 行为完全一致。")
    print(f"对比结果已保存：{out_csv.name}")
    if not same:
        raise RuntimeError("无头模式与有头模式返回的页面信息不一致")

    return (
        f"无头 {headless_row['启动并加载耗时(s)']}s，"
        f"有头 {headed_row['启动并加载耗时(s)']}s，标题一致"
    )


def main() -> None:
    ensure_dirs()
    with capture_log("run_task3.txt"):
        run()


if __name__ == "__main__":
    main()
