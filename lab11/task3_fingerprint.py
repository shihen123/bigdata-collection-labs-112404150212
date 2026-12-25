# -*- coding: utf-8 -*-
"""任务3：浏览器指纹与请求头伪装。

手动设置 User-Agent、视口、屏幕、语言、时区与额外请求头，并在原型层
覆盖 navigator.webdriver（不写实例自有属性），逐项检查一致性。
"""

from __future__ import annotations

from playwright.sync_api import sync_playwright

from browser_utils import (
    banner,
    bot_info,
    goto_bot,
    parse_bot_tables,
    save_csv,
    summarize_rows,
)
from config import (
    EXTRA_HEADERS,
    IMAGE_DIR,
    LOCALE,
    SCREEN,
    TIMEZONE,
    USER_AGENT,
    VIEWPORT,
)

INIT_SCRIPT = """Object.defineProperty(Navigator.prototype, "webdriver", {
  get: () => false
});"""


def create_context(browser):
    """四项自洽的指纹参数：UA、视口、屏幕、语言/时区，并附加请求头。"""
    return browser.new_context(
        user_agent=USER_AGENT,
        locale=LOCALE,
        viewport=VIEWPORT,
        screen=SCREEN,
        timezone_id=TIMEZONE,
        extra_http_headers=EXTRA_HEADERS,
    )


def run() -> str:
    banner("任务3  浏览器指纹与请求头伪装（UA / 视口 / 屏幕 / 语言 / 请求头 / 原型覆盖）")
    captured_headers: dict[str, str] = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = create_context(browser)
        page = context.new_page()
        # 只在原型层覆盖，避免在 navigator 实例上留下自有属性
        page.add_init_script(INIT_SCRIPT)

        def on_request(request):
            if request.resource_type == "document" and not captured_headers:
                captured_headers.update({k.lower(): v for k, v in request.headers.items()})

        page.on("request", on_request)
        goto_bot(page)
        info = bot_info(page)
        rows = parse_bot_tables(page)
        stats = summarize_rows(rows)

        print(f"navigator.webdriver：{info['webdriver']}")
        print(f"hasOwnProperty('webdriver')：{info['hasOwnWebdriver']}（False 表示只在原型层覆盖）")
        print(f"navigator.userAgent：{info['userAgent']}")
        print(f"navigator.language / languages：{info['language']} / {info['languages']}")
        print(f"navigator.platform：{info['platform']}；plugins：{info['plugins']}")
        print(f"视口 innerWidth×innerHeight：{info['viewport']}；screen：{info['screen']}")
        print(f"请求头 Accept-Language：{captured_headers.get('accept-language', '—')}")
        print(f"请求头 Referer：{captured_headers.get('referer', '—')}")
        print(f"主检测表：通过 {stats['主检测表']['通过']} / 失败 {stats['主检测表']['失败']}")
        for r in rows:
            if r["table"] == "主检测表" and r["status"] != "通过":
                print(f"  失败项：{r['test']} -> {r['result']}")
        print(f"指纹扫描：通过 {stats['指纹扫描']['通过']} / 失败 {stats['指纹扫描']['失败']} "
              f"/ 警告 {stats['指纹扫描']['警告']}")
        page.locator("table").first.screenshot(
            path=str(IMAGE_DIR / "09_task3_bot_fingerprint.png")
        )
        browser.close()

    accept_language = captured_headers.get("accept-language", "")
    referer = captured_headers.get("referer", "")
    checks = [
        ("navigator.webdriver", "False", str(info["webdriver"]), info["webdriver"] is False),
        ("实例自有属性 hasOwnProperty('webdriver')", "False",
         str(info["hasOwnWebdriver"]), info["hasOwnWebdriver"] is False),
        ("User-Agent", "Chrome/161.0.0.0",
         "Chrome/161.0.0.0（与配置一致）" if info["userAgent"] == USER_AGENT else info["userAgent"],
         info["userAgent"] == USER_AGENT),
        ("navigator.language", "zh-CN", info["language"], info["language"] == "zh-CN"),
        ("navigator.languages 含 zh-CN", "含 zh-CN", "/".join(info["languages"]),
         "zh-CN" in info["languages"]),
        ("screen 分辨率", "1920x1080", info["screen"], info["screen"] == "1920x1080"),
        ("viewport 视口", "1920x1080", info["viewport"], info["viewport"] == "1920x1080"),
        ("请求头 Accept-Language", "含 zh-CN", accept_language or "—",
         "zh-cn" in accept_language.lower()),
        ("请求头 Referer", EXTRA_HEADERS["Referer"], referer or "—",
         referer == EXTRA_HEADERS["Referer"]),
        ("主检测表 WebDriver 项", "missing (passed)",
         next((r["result"] for r in rows if r["test"].startswith("WebDriver (New)")), "—"),
         all(r["status"] == "通过" for r in rows if r["table"] == "主检测表")),
    ]
    print("\n一致性检查：")
    check_rows = []
    for name, expect, actual, ok in checks:
        print(f"  [{'通过' if ok else '失败'}] {name}：期望 {expect}，实际 {actual}")
        check_rows.append([name, expect, actual, "通过" if ok else "失败"])
    save_csv("task3_fingerprint.csv", ["检查项", "期望值", "实际值", "是否通过"], check_rows)

    passed = sum(1 for _, _, _, ok in checks if ok)
    return (f"指纹伪装 {passed}/{len(checks)} 项一致；webdriver={info['webdriver']}，"
            f"hasOwnProperty={info['hasOwnWebdriver']}，主检测表失败 {stats['主检测表']['失败']} 项")


if __name__ == "__main__":
    run()
