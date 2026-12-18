# -*- coding: utf-8 -*-
"""
案例1：豆瓣图书《新书速递》爬取并存入 MySQL（教材 5.3 节 P106）

目标站点：http://www.bspider.top/doubanbook/
页面结构：
    <div class="article"> / <div class="aside">
      <ul class="cover-col-4">
        <li>
          <div class="detail-frame">
            <h2><a href="https://book.douban.com/subject/xxx/">三只忧伤的老虎</a></h2>
            <p class="rating"><span class="font-small">9.6</span></p>
            <p class="color-gray">[古巴] 作者 / 四川人民出版社 / 2021-7</p>
   页面含“虚构类”“非虚构类”两组列表，每组 20 本，共 40 本，无分页。

存储表：spider.bookinfo
    id, bookname(书名), score(评分), author(作者), press(出版社),
    pubdate(出版时间), category(分类：虚构类/非虚构类), link(详情链接)

运行：python case1_douban_books.py
"""

import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
from bs4 import BeautifulSoup

from config import DOUBAN_URL, HEADERS, MAX_RETRIES, REQUEST_TIMEOUT
from db_utils import ensure_database, fetch_all, get_connection, print_table, truncate_table

TABLE = "bookinfo"
TABLE_DDL = """
CREATE TABLE IF NOT EXISTS bookinfo (
    id       INT AUTO_INCREMENT PRIMARY KEY COMMENT '编号',
    bookname VARCHAR(100) NOT NULL COMMENT '书名',
    score    VARCHAR(20)  DEFAULT '' COMMENT '评分（可能为“评价人数不足”或空）',
    author   VARCHAR(200) DEFAULT '' COMMENT '作者',
    press    VARCHAR(150) DEFAULT '' COMMENT '出版社',
    pubdate  VARCHAR(20)  DEFAULT '' COMMENT '出版时间',
    category VARCHAR(20)  DEFAULT '' COMMENT '分类：虚构类/非虚构类',
    link     VARCHAR(255) DEFAULT '' COMMENT '详情页链接'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='豆瓣图书-新书速递（案例1）'
"""


def _norm(text):
    return " ".join((text or "").split())


def fetch_html(url):
    """请求页面：使用浏览器 UA、关闭环境代理、失败自动重试。"""
    session = requests.Session()
    session.trust_env = False          # 避免本机代理不稳定导致读超时
    session.headers.update(HEADERS)
    last_err = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            print(f"[请求] 第 {attempt} 次 GET {url}")
            resp = session.get(url, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding or "utf-8"
            print(f"[响应] HTTP {resp.status_code}，{len(resp.content)} 字节，耗时 {resp.elapsed.total_seconds():.2f}s")
            return resp.text
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"[重试] 请求失败：{type(e).__name__}: {e}")
            time.sleep(2)
    raise RuntimeError(f"请求失败（重试 {MAX_RETRIES} 次）：{last_err}")


def parse_gray(gray_text):
    """拆分 p.color-gray：“作者 / 出版社 / 出版时间”，多作者时作者段用 ' / ' 连接。"""
    parts = [p.strip() for p in _norm(gray_text).split(" / ") if p.strip()]
    if len(parts) >= 3:
        return " / ".join(parts[:-2]), parts[-2], parts[-1]
    if len(parts) == 2:
        return parts[0], parts[1], ""
    return (parts[0] if parts else ""), "", ""


def parse_books(html):
    """解析“虚构类 / 非虚构类”两个 ul.cover-col-4 列表，返回图书字典列表。"""
    soup = BeautifulSoup(html, "lxml")
    books = []
    for ul in soup.select("ul.cover-col-4"):
        h2 = ul.find_previous("h2")
        category = _norm(h2.get_text(" ", strip=True)).split("·")[0].strip() if h2 else ""
        items = ul.select(":scope > li")
        got = 0
        for li in items:
            title_a = li.select_one(".detail-frame h2 a")
            if not title_a:
                continue
            score_el = li.select_one("p.rating .font-small")
            gray_el = li.select_one("p.color-gray")
            author, press, pubdate = parse_gray(gray_el.get_text(" ", strip=True) if gray_el else "")
            books.append({
                "bookname": _norm(title_a.get_text(strip=True)),
                "score": _norm(score_el.get_text(strip=True)) if score_el else "",
                "author": author,
                "press": press,
                "pubdate": pubdate,
                "category": category,
                "link": title_a.get("href", ""),
            })
            got += 1
        print(f"[解析] {category or '未知分类'}：{got} 本（本分类列表共 {len(items)} 个 li）")
    return books


def save_books(books):
    """将图书数据批量写入 MySQL 的 bookinfo 表。"""
    ensure_database()
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(TABLE_DDL)
            truncate_table(conn, TABLE)
            sql = (
                "INSERT INTO bookinfo (bookname, score, author, press, pubdate, category, link) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s)"
            )
            rows = [(b["bookname"], b["score"], b["author"], b["press"], b["pubdate"], b["category"], b["link"]) for b in books]
            cur.executemany(sql, rows)
            conn.commit()
            print(f"[入库] executemany() 写入 bookinfo 共 {len(rows)} 条，commit() 成功")
            total = fetch_all(conn, "SELECT COUNT(*) AS n FROM bookinfo")[0]["n"]
            cats = fetch_all(conn, "SELECT category, COUNT(*) AS n FROM bookinfo GROUP BY category ORDER BY category")
            print(f"[校验] bookinfo 当前记录数：{total}；分类统计：" + "，".join(f"{c['category']} {c['n']} 本" for c in cats))
            preview = fetch_all(
                conn,
                "SELECT id, bookname, score, author, press, pubdate, category FROM bookinfo ORDER BY id LIMIT 6",
            )
            print("[预览] SELECT ... FROM bookinfo ORDER BY id LIMIT 6：")
            print_table(preview, ["id", "bookname", "score", "author", "press", "pubdate", "category"], max_col_width=18)
    finally:
        conn.close()


def main():
    print("=" * 74)
    print("案例1  豆瓣图书《新书速递》爬取并存入 MySQL（bookinfo 表）")
    print("=" * 74)
    try:
        html = fetch_html(DOUBAN_URL)
    except Exception as e:  # noqa: BLE001
        print("[失败] 无法访问目标站点：", e)
        return 1
    books = parse_books(html)
    if not books:
        print("[失败] 未解析到图书数据，请检查页面结构是否变化")
        return 1
    no_score = sum(1 for b in books if not b["score"])
    lack_pub = sum(1 for b in books if not b["pubdate"])
    print(f"[汇总] 共解析 {len(books)} 本图书；评分为空 {no_score} 本（页面显示“评价人数不足”或未显示），出版时间缺失 {lack_pub} 本")
    save_books(books)
    print("[完成] 案例1 豆瓣图书数据已存入数据库 spider.bookinfo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
