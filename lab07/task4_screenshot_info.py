# -*- coding: utf-8 -*-
"""任务4  页面截图与页面信息获取。

对应实验要求4：访问百度首页，获取页面标题、URL、HTML 源码长度；保存
整页截图（full_page=True）与搜索按钮元素截图。百度首页改版频繁，参考
资料中的 #chat-submit-button 已失效，因此先用 count() 逐个探测候选选择器，
再用语义定位 get_by_role("button", name="百度一下") 兜底。
"""

from __future__ import annotations

from PIL import Image
from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log, launch_browser, new_context
from config import (
    BAIDU_URL,
    IMAGE_DIR,
    NAV_TIMEOUT,
    OUTPUT_DIR,
    WAIT_TIMEOUT,
    ensure_dirs,
)

# 百度搜索按钮的历史 id（含指导书中的 #chat-submit-button）与当前 id
CANDIDATE_SELECTORS = ["#chat-submit-button", "#su", "#ci-submit-button"]


def probe_search_button(page) -> dict:
    """用 count() 探测候选选择器，再用语义定位兜底并截取元素图。"""
    print("\n搜索按钮选择器探测（count()）：")
    for selector in CANDIDATE_SELECTORS:
        print(f"  {selector:<20} 命中数量：{page.locator(selector).count()}")

    btn = page.get_by_role("button", name="百度一下")
    print(f"  语义定位 get_by_role('button', name='百度一下') 命中数量：{btn.count()}")
    if btn.count() == 0:
        raise RuntimeError("未找到百度搜索按钮，元素截图无法完成")

    btn.first.screenshot(path=str(IMAGE_DIR / "09_baidu_search_btn.png"))
    box = btn.first.bounding_box() or {}
    print(
        "元素截图     ：09_baidu_search_btn.png  "
        f"尺寸 {int(box.get('width', 0))}x{int(box.get('height', 0))}"
    )
    return box


def run() -> str:
    banner("任务4  页面截图与页面信息获取")

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        # 用 1280×600 的较矮视口，便于对比“视口截图”与“整页截图”的高度差异
        viewport = {"width": 1280, "height": 600}
        context = new_context(browser, viewport=viewport)
        page = context.new_page()

        page.goto(BAIDU_URL, wait_until="load", timeout=NAV_TIMEOUT)
        page.wait_for_load_state("networkidle", timeout=WAIT_TIMEOUT)

        title = page.title()
        url = page.url
        html_len = len(page.content())
        scroll_height = page.evaluate("document.documentElement.scrollHeight")
        print(f"页面标题     ：{title}")
        print(f"当前URL      ：{url}")
        print(f"页面源码长度 ：{html_len}")
        print(f"视口高度     ：{viewport['height']}，页面滚动高度：{scroll_height}")

        # 1) 整页截图：必须显式指定 full_page=True，否则只截当前视口
        full_path = IMAGE_DIR / "08_baidu_full.png"
        page.screenshot(path=str(full_path), full_page=True)
        with Image.open(full_path) as img:
            full_size = img.size
        print(f"整页截图     ：{full_path.name}  尺寸 {full_size[0]}x{full_size[1]}")

        # 2) 元素截图
        box = probe_search_button(page)

        # 把页面信息写入文本文件，便于复核
        info_path = OUTPUT_DIR / "task4_page_info.txt"
        info_path.write_text(
            "\n".join(
                [
                    f"页面标题：{title}",
                    f"当前URL：{url}",
                    f"页面源码长度：{html_len}",
                    f"视口高度：{viewport['height']}，页面滚动高度：{scroll_height}",
                    f"整页截图：{full_path.name} ({full_size[0]}x{full_size[1]})",
                    "元素截图：09_baidu_search_btn.png",
                    "命中按钮的定位方式：get_by_role('button', name='百度一下')",
                ]
            ),
            encoding="utf-8",
        )
        context.close()
        browser.close()

    print("\n[结论] 已生成整页截图与元素截图，并读取到标题、URL、源码长度。")
    return (
        f"整页截图 {full_size[0]}x{full_size[1]}，"
        f"元素截图 {int(box.get('width', 0))}x{int(box.get('height', 0))}，"
        f"源码长度 {html_len}"
    )


def main() -> None:
    ensure_dirs()
    with capture_log("run_task4.txt"):
        run()


if __name__ == "__main__":
    main()
