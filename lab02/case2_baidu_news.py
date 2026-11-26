# -*- coding: utf-8 -*-
"""案例2  百度新闻爬取（教材 4.3 节，P77）

目标网页：http://www.bspider.top/baidunews/
爬取字段：新闻类型、新闻标题、新闻详情页链接
存储位置：output/baidunews.csv

实现思路（对应教材 4.3.2 任务分析）
    首页「热点要闻」的 HTML 结构分成两块，需要用两个 CSS 选择器分别定位：
        1. 热点新闻：外层被 class="hotnews" 的 div 包裹，
           结构为 div.hotnews > ul > li > strong > a
        2. 焦点新闻：外层是 class="focuslistnews" 的 ul，
           结构为 ul.focuslistnews > li > a

    页面上还有「国内、国际、军事、财经……」等 TAB，每个 TAB 面板里
    都有一份结构相同的列表，直接写 ul.focuslistnews 会匹配到 100 多条。
    因此把选择器限定在当前激活的面板 div#pane-news 之内，
    只取首页默认显示的那一块新闻。
"""

from __future__ import annotations

import os
import re
import sys

from bs4 import BeautifulSoup

from spider_utils import get_html, save_csv

URL = "http://www.bspider.top/baidunews/"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CSV_PATH = os.path.join(BASE_DIR, "output", "baidunews.csv")

HEADER = ["新闻类型", "新闻标题", "新闻链接"]

# 列表里夹带的「专题」「图集」「更多」等附属链接，不是新闻标题，过滤掉
SKIP_TITLES = {"专题", "更多", "图集", "视频", "图片"}


def _clean(text):
    """去掉标题里的多余空白（源码中常带换行和缩进）。"""
    return re.sub(r"\s+", "", text or "")


def parser(html):
    """解析函数：提取「热点新闻」与「焦点新闻」的标题和链接，返回二维列表。

    参数
        html  网页 HTML 源码字符串

    返回
        [[新闻类型, 新闻标题, 新闻链接], ...]
    """
    soup = BeautifulSoup(html, "lxml")          # HTML 转换为 soup 对象
    out_list = []                               # 解析函数输出数据的列表

    # ---------- 1. 热点新闻：div.hotnews 下的 li ----------
    hot_items = soup.select("div#pane-news div.hotnews li")
    for li in hot_items:
        for a in li.select("a"):
            title = _clean(a.get_text())
            if not title or title in SKIP_TITLES:
                continue
            out_list.append(["热点新闻", title, a.get("href", "").strip()])

    # ---------- 2. 焦点新闻：ul.focuslistnews 下的 li ----------
    focus_items = soup.select("div#pane-news ul.focuslistnews > li")
    for li in focus_items:
        for a in li.select("a"):
            title = _clean(a.get_text())
            if not title or title in SKIP_TITLES:
                continue
            out_list.append(["焦点新闻", title, a.get("href", "").strip()])

    return out_list


def main():
    html = get_html(URL)
    if html is None:
        print("网页获取失败：请检查网络连接或目标站点是否可访问。", file=sys.stderr)
        return

    out_list = parser(html)

    hot_count = sum(1 for item in out_list if item[0] == "热点新闻")
    focus_count = len(out_list) - hot_count
    print(f"共解析到 {len(out_list)} 条新闻（热点新闻 {hot_count} 条、焦点新闻 {focus_count} 条），前 3 条：")
    for item in out_list[:3]:
        print("   ", item)

    save_csv(out_list, CSV_PATH, header=HEADER)


if __name__ == "__main__":
    main()
