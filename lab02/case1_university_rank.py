# -*- coding: utf-8 -*-
"""案例1  中国大学排名爬取存储（教材 4.2 节，P73）

目标网页：http://www.bspider.top/gaosan/
爬取字段：学校名称、总分、全国排名、星级排名、办学层次
存储位置：output/school.csv

实现思路（对应教材 4.2.2 任务分析）
    1. 用浏览器开发者工具（F12 -> Elements）观察页面，发现排名表
       由 <table> 布局，数据行都在 <tbody> 下，表头行 class="firstRow"。
    2. 在 Elements 面板 Ctrl+F 输入 CSS 选择器 "table>tbody>tr"，
       匹配到 821 行，与网页显示的 821 所高校一致，确定外层选择器。
    3. 每行是 6 个 <td>（名次、学校名称、总分、全国排名、星级排名、
       办学层次），在 row 的基础上再次 select("td") 做「二次查找」，
       按顺序取需要的单元格。这就是教材所说的二次查找方式。
"""

from __future__ import annotations

import os
import sys

from bs4 import BeautifulSoup

from spider_utils import get_html, save_csv

URL = "http://www.bspider.top/gaosan/"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_PATH = os.path.join(BASE_DIR, "output", "school.csv")

# 教材的爬取字段中不含「名次」，因此 td 下标从 1 开始取
HEADER = ["学校名称", "总分", "全国排名", "星级排名", "办学层次"]


def parser(html):
    """解析函数：从网页 HTML 中提取排名数据，返回二维列表。

    参数
        html  网页 HTML 源码字符串

    返回
        [[学校名称, 总分, 全国排名, 星级排名, 办学层次], ...]
    """
    soup = BeautifulSoup(html, "lxml")          # HTML 转换为 soup 对象
    out_list = []                               # 解析函数输出数据的列表

    # 外层查找：一次性取出表格中的所有数据行（含首行表头，共 821 行）
    for row in soup.select("table>tbody>tr"):
        td_html = row.select("td")              # 二次查找：取出该行的所有单元格
        if len(td_html) < 6:                    # 防御：跳过结构不完整的行
            continue
        if td_html[0].text.strip() == "名次":    # 首行是表头，写入时用自定义表头
            continue
        row_data = [
            td_html[1].text.strip(),            # 学校名称
            td_html[2].text.strip(),            # 总分
            td_html[3].text.strip(),            # 全国排名
            td_html[4].text.strip(),            # 星级排名
            td_html[5].text.strip(),            # 办学层次
        ]
        out_list.append(row_data)               # 每行数据插入输出列表

    return out_list


def main():
    html = get_html(URL)
    if html is None:
        print("网页获取失败：请检查网络连接或目标站点是否可访问。", file=sys.stderr)
        return

    out_list = parser(html)
    print(f"共解析到 {len(out_list)} 条高校排名数据，前 3 条：")
    for item in out_list[:3]:
        print("   ", item)

    save_csv(out_list, CSV_PATH, header=HEADER)


if __name__ == "__main__":
    main()
