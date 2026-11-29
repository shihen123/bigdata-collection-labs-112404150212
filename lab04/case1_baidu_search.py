# -*- coding: utf-8 -*-
"""案例1  Selenium 自动完成百度检索（实验要求（1））

流程
    1. 打开百度首页 https://www.baidu.com
    2. 定位搜索输入框，逐字输入关键词（模拟人工键入）
    3. 回车提交检索
    4. 显式等待检索结果出现，解析每条的标题 / 链接 / 摘要
    5. 截图留证，结果写入 output/baidu_results.csv

说明
    百度首页已改版，页面上传统的 <input id="kw"> 已被隐藏，
    当前可见的输入框是 <textarea id="chat-textarea">，提交按钮是
    <button id="chat-submit-button">。本案例使用新的选择器。
"""

from __future__ import annotations

import os
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from driver_utils import create_driver, elapsed, shot, wait_count, wait_visible
from storage import save_csv

KEYWORD = os.environ.get("LAB04_KEYWORD", "大数据采集与处理")
MAX_RESULTS = 10          # 最多取前 10 条结果
HOME_URL = "https://www.baidu.com"

HEADER = ["序号", "检索结果标题", "链接"]


def open_and_search(driver, keyword: str) -> None:
    """打开百度首页，输入关键词并提交检索。"""
    driver.get(HOME_URL)
    # 显式等待输入框可见。老版 #kw 已隐藏，这里用当前可见的 #chat-textarea
    box = wait_visible(driver, (By.ID, "chat-textarea"))
    box.click()
    for ch in keyword:            # 逐字输入，模拟人工键入的节奏
        box.send_keys(ch)
        time.sleep(0.05)
    time.sleep(0.5)
    box.send_keys(Keys.ENTER)     # 回车提交检索
    print(f"   已在搜索框输入「{keyword}」并提交检索")


def parser(driver):
    """解析检索结果页：返回 [[标题, 链接], ...]。"""
    boxes = wait_count(driver, (By.CSS_SELECTOR, "#content_left .c-container"), count=1)
    print(f"   页面共加载 {len(boxes)} 个结果块")

    out_list = []
    seen = set()
    for box in boxes:
        h3_list = box.find_elements(By.CSS_SELECTOR, "h3")
        if not h3_list:
            continue
        title = h3_list[0].text.replace("\n", " ").strip()
        if not title or title in seen:
            continue
        link = h3_list[0].find_elements(By.CSS_SELECTOR, "a")
        href = link[0].get_attribute("href") if link else ""
        # 跳过没有链接的块（如「大家还在搜」这类聚合块）
        if not href:
            continue
        # 推广结果走 baidu.php 跳转，正常结果走 baidu.com/link?url=，据此过滤广告
        if "baidu.php" in href:
            continue
        seen.add(title)
        out_list.append([len(out_list) + 1, title, href])
        if len(out_list) >= MAX_RESULTS:
            break
    return out_list


def main():
    start = time.time()
    print("=" * 60)
    print("案例1  百度检索自动化（Selenium + Edge）")
    print("=" * 60)

    driver = create_driver(headless=False)
    try:
        open_and_search(driver, KEYWORD)
        out_list = parser(driver)
        print(f"   解析到 {len(out_list)} 条有效结果，前 3 条：")
        for item in out_list[:3]:
            print("     ", item[1][:40])
        shot(driver, "02_baidu_result.png")
        save_csv(out_list, "baidu_results.csv", header=HEADER)
    finally:
        driver.quit()
        print(f"   浏览器已关闭，本案例耗时 {elapsed(start)}")


if __name__ == "__main__":
    main()
