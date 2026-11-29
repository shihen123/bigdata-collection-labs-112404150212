# -*- coding: utf-8 -*-
"""案例2  Selenium 模拟鼠标翻页爬取软科中国大学排名（实验要求（2））

目标网页：https://www.shanghairanking.cn/rankings/bcur/2025
数据字段：排名、学校名称、英文名称、办学标签、省市、类型、总分、办学层次
存储位置：output/shanghairanking.csv

流程
    1. 打开软科 2025 中国大学排名页面（页面数据由 JS 动态渲染，requests 拿不到，
       所以必须用 Selenium 驱动真实浏览器）
    2. 解析当前页表格的 30 行数据
    3. 用 ActionChains 把鼠标移到分页按钮上点击「下一页」，实现模拟鼠标翻页
    4. 循环翻完全部分页，截图留证，最后统一写入 CSV
"""

from __future__ import annotations

import os
import time

from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait

from driver_utils import create_driver, elapsed, shot, wait_count
from storage import save_csv

URL = "https://www.shanghairanking.cn/rankings/bcur/2025"

# 分页总数 20 页（每页 30 条）；可用环境变量 LAB04_PAGES 调整
MAX_PAGES = int(os.environ.get("LAB04_PAGES", "20"))

HEADER = ["排名", "学校名称", "英文名称", "办学标签", "省市", "类型", "总分", "办学层次"]


def parse_table(driver):
    """解析当前页表格，返回 [[排名, 学校名称, 英文名, 标签, 省市, 类型, 总分, 办学层次], ...]"""
    rows = wait_count(driver, (By.CSS_SELECTOR, "table tbody tr"), count=1)
    out_list = []
    for tr in rows:
        tds = tr.find_elements(By.TAG_NAME, "td")
        if len(tds) < 6:
            continue
        # 学校名称单元格包含三行：中文名 / 英文名 / 办学标签（双一流/985/211）
        lines = [x.strip() for x in tds[1].text.split("\n") if x.strip()]
        cn_name = lines[0] if lines else ""
        en_name = lines[1] if len(lines) > 1 else ""
        tags = "/".join(lines[2:]) if len(lines) > 2 else ""
        out_list.append([
            tds[0].text.strip(),      # 排名
            cn_name,                  # 学校名称
            en_name,                  # 英文名称
            tags,                     # 办学标签
            tds[2].text.strip(),      # 省市
            tds[3].text.strip(),      # 类型
            tds[4].text.strip(),      # 总分
            tds[5].text.strip(),      # 办学层次
        ])
    return out_list


def click_next_page(driver, current_page: int) -> bool:
    """模拟鼠标翻页：滚动到底部 → 鼠标移到「下一页」上点击 → 等待页码变化。

    返回 True 表示翻页成功，False 表示已到最后一页。
    """
    nxt = driver.find_element(By.CSS_SELECTOR, ".ant-pagination-next")
    # 分页控件在页面底部，先滚动到底，让按钮进入可视区域
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(0.6)

    if "ant-pagination-disabled" in (nxt.get_attribute("class") or ""):
        return False

    # ActionChains 模拟真实鼠标：移动到按钮 → 悬停 → 左键点击
    ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()

    # 显式等待：当前激活页码变成 current_page + 1，说明新一页已渲染
    WebDriverWait(driver, 20).until(
        lambda d: d.find_element(By.CSS_SELECTOR, ".ant-pagination-item-active")
        .text.strip() == str(current_page + 1)
    )
    return True


def main():
    start = time.time()
    print("=" * 60)
    print("案例2  软科中国大学排名翻页爬取（Selenium + Edge）")
    print("=" * 60)

    driver = create_driver(headless=False)
    out_list = []
    try:
        driver.get(URL)
        wait_count(driver, (By.CSS_SELECTOR, "table tbody tr"), count=30)
        time.sleep(1)
        print(f"   页面标题：{driver.title}")
        shot(driver, "04_rank_page1.png")

        page = 1
        while page <= MAX_PAGES:
            rows = parse_table(driver)          # 解析当前页
            out_list.extend(rows)
            print(f"   第 {page:2d} 页解析 {len(rows)} 条，累计 {len(out_list)} 条")

            if page == MAX_PAGES:
                break
            if not click_next_page(driver, page):   # 模拟鼠标翻页
                print("   已到最后一页，提前结束")
                break
            page += 1
            time.sleep(1)

        shot(driver, "06_rank_page20.png")
        save_csv(out_list, "shanghairanking.csv", header=HEADER)
        print(f"   前 3 条：{[r[1] for r in out_list[:3]]}")
    finally:
        driver.quit()
        print(f"   浏览器已关闭，本案例耗时 {elapsed(start)}")


if __name__ == "__main__":
    main()
