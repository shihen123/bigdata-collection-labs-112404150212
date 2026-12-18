# -*- coding: utf-8 -*-
"""
案例2：安居客重庆二手房信息爬取并存入 MySQL（教材 5.4 节 P113）

目标站点：http://www.bspider.top/anjuke/
页面结构（每个房源一个 div.property，每页 60 条）：
    <div class="property">
      <a class="property-ex" href="https://chongqing.anjuke.com/prop/view/A5887814286?...">
        <h3 class="property-content-title-name">卖点标题</h3>
        <div class="property-content-info">
          <p class="property-content-info-attribute">3室2厅1卫</p>      -> 户型
          <p class="property-content-info-text">89.9㎡</p>            -> 面积
          <p class="property-content-info-text">南北</p>              -> 朝向
          <p class="property-content-info-text">低层(共27层)</p>      -> 楼层
          <p class="property-content-info-text">2019年建造</p>        -> 建造年代
        </div>
        <div class="property-content-info property-content-info-comm">
          <p class="property-content-info-comm-name">万科金域学府翰林菁华里</p>  -> 楼盘/小区
          <p class="property-content-info-comm-address"><span>南岸</span>...</p> -> 地址
        </div>
        <div class="property-price">
          <p class="property-price-total"><span class="property-price-total-num">148</span>万</p> -> 总价
          <p class="property-price-average">16465元/㎡</p>            -> 单价
        </div>
      </a>
    </div>
分页：底部分页“下一页”链接形如 ?page=2，实测有效页 ?page=1 ~ ?page=10，共 600 条，第 10 页后 next 为 #。

注意：站点对默认爬虫 UA 会返回“访问验证 / 请卸载删除后访问”的反爬页面，
      必须携带浏览器 User-Agent 才能获取正常列表页（见 config.HEADERS）。

存储表：spider.houseinfo
运行：python case2_anjuke_houses.py
"""

import os
import sys
import time
from urllib.parse import urljoin

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import requests
from bs4 import BeautifulSoup

from config import ANJUKE_MAX_PAGES, ANJUKE_URL, HEADERS, MAX_RETRIES, REQUEST_TIMEOUT
from db_utils import ensure_database, fetch_all, get_connection, print_table, truncate_table

TABLE = "houseinfo"
TABLE_DDL = """
CREATE TABLE IF NOT EXISTS houseinfo (
    id          INT AUTO_INCREMENT PRIMARY KEY COMMENT '编号',
    title       VARCHAR(200) NOT NULL COMMENT '卖点标题',
    community   VARCHAR(100) DEFAULT '' COMMENT '楼盘/小区',
    address     VARCHAR(200) DEFAULT '' COMMENT '地址（区域-板块-门牌）',
    layout      VARCHAR(50)  DEFAULT '' COMMENT '户型（如 3室2厅1卫）',
    area        VARCHAR(30)  DEFAULT '' COMMENT '建筑面积（如 89.9㎡）',
    direction   VARCHAR(30)  DEFAULT '' COMMENT '朝向',
    floor_level VARCHAR(50)  DEFAULT '' COMMENT '楼层（如 低层(共27层)）',
    build_year  VARCHAR(40)  DEFAULT '' COMMENT '建造年代',
    total_price VARCHAR(20)  DEFAULT '' COMMENT '总价（如 148万）',
    unit_price  VARCHAR(30)  DEFAULT '' COMMENT '单价（如 16465元/㎡）',
    link        VARCHAR(255) DEFAULT '' COMMENT '房源详情链接'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='安居客重庆二手房（案例2）'
"""


def _norm(text):
    return " ".join((text or "").split())


def build_session():
    session = requests.Session()
    session.trust_env = False          # 绕过不稳定的本机代理
    session.headers.update(HEADERS)    # 携带浏览器 UA，避免反爬验证页
    return session


def fetch_page(session, url):
    last_err = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = session.get(url, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
            resp.encoding = resp.apparent_encoding or "utf-8"
            if "访问验证" in resp.text or "抓取工具" in resp.text:
                raise RuntimeError("返回反爬验证页（请检查 User-Agent）")
            return resp.text
        except Exception as e:  # noqa: BLE001
            last_err = e
            print(f"[重试] {url} 第 {attempt} 次失败：{type(e).__name__}: {e}")
            time.sleep(2)
    raise RuntimeError(f"请求失败：{url} -> {last_err}")


def parse_page(html, page_no):
    """解析一页 60 条房源，返回字典列表和“下一页”链接。"""
    soup = BeautifulSoup(html, "lxml")
    base = ANJUKE_URL
    rows = []
    for card in soup.select("div.property"):
        link_a = card.select_one("a.property-ex")
        title_el = card.select_one("h3.property-content-title-name")
        if not title_el:
            continue
        infos = card.select("div.property-content-info")
        main_info = infos[0] if infos else None
        comm_info = infos[1] if len(infos) > 1 else None

        layout_el = main_info.select_one("p.property-content-info-attribute") if main_info else None
        layout = _norm(layout_el.get_text("", strip=True)) if layout_el else ""
        extras = [_norm(p.get_text(" ", strip=True)) for p in main_info.select("p.property-content-info-text")] if main_info else []
        area = direction = floor_level = build_year = ""
        for text in extras:
            if "㎡" in text or "平米" in text:
                area = text
            elif "年" in text and "建" in text:
                build_year = text
            elif ("层" in text or "楼" in text) and any(ch.isdigit() for ch in text):
                floor_level = text
            elif any(k in text for k in ("东", "南", "西", "北")):
                direction = text

        community = ""
        if comm_info:
            name_el = comm_info.select_one("p.property-content-info-comm-name")
            community = _norm(name_el.get_text(" ", strip=True)) if name_el else ""
        address = ""
        if comm_info:
            addr_el = comm_info.select_one("p.property-content-info-comm-address")
            if addr_el:
                spans = [_norm(s.get_text(strip=True)) for s in addr_el.find_all("span") if s.get_text(strip=True)]
                address = "-".join(spans) if spans else _norm(addr_el.get_text(" ", strip=True))

        total_el = card.select_one(".property-price-total")
        total_price = _norm(total_el.get_text("", strip=True)) if total_el else ""
        avg_el = card.select_one(".property-price-average")
        unit_price = _norm(avg_el.get_text("", strip=True)) if avg_el else ""
        link = (link_a.get("href", "") if link_a else "").split("?")[0]

        rows.append({
            "title": _norm(title_el.get_text(" ", strip=True)),
            "community": community,
            "address": address,
            "layout": layout,
            "area": area,
            "direction": direction,
            "floor_level": floor_level,
            "build_year": build_year,
            "total_price": total_price,
            "unit_price": unit_price,
            "link": link,
        })

    next_a = soup.select_one("a.next")
    next_url = ""
    if next_a:
        href = (next_a.get("href") or "").strip()
        if href and href != "#" and "page=" in href:
            next_url = urljoin(base, href)
    return rows, next_url


def crawl():
    session = build_session()
    all_rows, seen_links = [], set()
    url = ANJUKE_URL
    page_no = 1
    while url and page_no <= ANJUKE_MAX_PAGES:
        html = fetch_page(session, url)
        rows, next_url = parse_page(html, page_no)
        added = 0
        for r in rows:
            key = r["link"] or r["title"]
            if key not in seen_links:
                seen_links.add(key)
                all_rows.append(r)
                added += 1
        print(f"[第 {page_no:2d} 页] HTTP 200，解析 {len(rows)} 条，去重后新增 {added} 条，下一页：{next_url or '无（已是最后一页）'}")
        if not next_url:
            break
        url = next_url
        page_no += 1
        time.sleep(1.0)                # 礼貌延时
    return all_rows


def save_houses(rows):
    ensure_database()
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(TABLE_DDL)
            truncate_table(conn, TABLE)
            sql = (
                "INSERT INTO houseinfo (title, community, address, layout, area, direction, "
                "floor_level, build_year, total_price, unit_price, link) "
                "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            )
            data = [
                (r["title"], r["community"], r["address"], r["layout"], r["area"], r["direction"],
                 r["floor_level"], r["build_year"], r["total_price"], r["unit_price"], r["link"])
                for r in rows
            ]
            cur.executemany(sql, data)
            conn.commit()
            print(f"[入库] executemany() 写入 houseinfo 共 {len(data)} 条，commit() 成功")
            total = fetch_all(conn, "SELECT COUNT(*) AS n FROM houseinfo")[0]["n"]
            print(f"[校验] houseinfo 当前记录数：{total}")
            preview = fetch_all(
                conn,
                "SELECT id, title, community, layout, area, total_price, unit_price FROM houseinfo ORDER BY id LIMIT 6",
            )
            print("[预览] SELECT ... FROM houseinfo ORDER BY id LIMIT 6：")
            print_table(preview, ["id", "title", "community", "layout", "area", "total_price", "unit_price"], max_col_width=18)
    finally:
        conn.close()


def main():
    print("=" * 74)
    print("案例2  安居客重庆二手房信息爬取并存入 MySQL（houseinfo 表）")
    print("=" * 74)
    try:
        rows = crawl()
    except Exception as e:  # noqa: BLE001
        print("[失败] 爬取中断：", e)
        return 1
    if not rows:
        print("[失败] 未解析到房源数据，请检查页面结构是否变化")
        return 1
    fields = ["title", "community", "address", "layout", "area", "direction", "floor_level",
              "build_year", "total_price", "unit_price", "link"]
    empty = {f: sum(1 for r in rows if not r[f]) for f in fields}
    print(f"[汇总] 共抓取 {len(rows)} 条不重复房源；各字段空值数：" +
          "，".join(f"{k}={v}" for k, v in empty.items() if v) or "无空值")
    save_houses(rows)
    print("[完成] 案例2 安居客二手房数据已存入数据库 spider.houseinfo")
    return 0


if __name__ == "__main__":
    sys.exit(main())
