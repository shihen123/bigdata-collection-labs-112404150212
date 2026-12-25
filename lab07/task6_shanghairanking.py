# -*- coding: utf-8 -*-
"""任务6  软科中国大学排名采集（2026 主榜前 10 名 + 2020—2026 年度对比）。

对应实验要求6：软科排名表格由 JavaScript 动态渲染，直接请求 HTML 拿不到
数据，必须等浏览器把表格画出来再取。等待分两步：先等 table 元素出现，
再用 wait_for_function 确认 tbody 中已经有数据行。

采集内容：
  * 2026 主榜首页 30 条 -> output/shanghairanking_2026_all.csv
  * 2026 主榜前 10 名   -> output/shanghairanking_2026_top10.csv
  * 2020—2026 各年前 10 -> output/shanghairanking_2020_2026_top10.csv（70 条）
  * 2026 页面截图       -> images/16_shanghairanking_2026_page.png
"""

from __future__ import annotations

import csv

from playwright.sync_api import sync_playwright

from browser_utils import banner, capture_log, launch_browser, new_context
from config import (
    CSV_ENCODING,
    EXPECTED_2026_TOP10,
    FOCUS_YEAR,
    IMAGE_DIR,
    NAV_TIMEOUT,
    OUTPUT_DIR,
    RANKING_URL,
    RANKING_YEARS,
    TOP_N,
    WAIT_TIMEOUT,
    ensure_dirs,
)

# 在页面内把表格的每个 tr 映射为 td 文本数组
EXTRACT_JS = """() => Array.from(document.querySelectorAll('table tbody tr')).map(tr => {
    const td = tr.querySelectorAll('td');
    return Array.from(td).map(x => x.innerText);
})"""

FIELDS = [
    "year", "rank", "school_cn", "school_en", "tags",
    "region", "type", "score", "level_score",
]


def parse_school(cell_text: str) -> tuple[str, str, str]:
    """拆分学校单元格：中文校名 / 英文校名 / 办学层次标签（如 双一流/985/211）。"""
    lines = [ln.strip() for ln in cell_text.splitlines() if ln.strip()]
    if not lines:
        return "", "", ""
    school_cn = lines[0]
    rest = lines[1:]
    school_en = ""
    if rest and rest[0].isascii():
        school_en = rest.pop(0)
    tags = "/".join(rest)
    return school_cn, school_en, tags


def collect_year(page, year: int) -> list[dict]:
    """打开某一年度排名页，等待表格渲染完成后解析全部行。"""
    url = RANKING_URL.format(year=year)
    page.goto(url, wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
    # 第一步：等 table 元素出现
    page.wait_for_selector("table", timeout=WAIT_TIMEOUT)
    # 第二步：等 tbody 中确实出现了数据行，避免“元素存在但内容为空”
    page.wait_for_function(
        "() => document.querySelectorAll('table tbody tr').length > 0",
        timeout=WAIT_TIMEOUT,
    )
    raw_rows = page.evaluate(EXTRACT_JS)

    records = []
    for cells in raw_rows:
        if len(cells) < 6:
            continue
        school_cn, school_en, tags = parse_school(cells[1])
        records.append(
            {
                "year": year,
                "rank": cells[0].strip(),
                "school_cn": school_cn,
                "school_en": school_en,
                "tags": tags,
                "region": cells[2].strip(),
                "type": cells[3].strip(),
                "score": cells[4].strip(),
                "level_score": cells[5].strip(),
            }
        )
    return records


def pad(text: str, width: int) -> str:
    """按显示宽度补空格（中文占 2 格），让控制台列对齐。"""
    display = sum(2 if ord(ch) > 127 else 1 for ch in text)
    return text + " " * max(0, width - display)


def write_csv(path, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding=CSV_ENCODING) as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def run() -> str:
    banner("任务6  软科中国大学排名采集（2020—2026）")

    all_records: list[dict] = []
    focus_records: list[dict] = []

    with sync_playwright() as p:
        browser = launch_browser(p, headless=True)
        context = new_context(browser)
        page = context.new_page()

        for year in RANKING_YEARS:
            records = collect_year(page, year)
            if not records:
                raise RuntimeError(f"{year} 年排名表格为空，采集失败")
            all_records.extend(records)
            top_n = records[:TOP_N]
            if year == FOCUS_YEAR:
                focus_records = records
                shot = IMAGE_DIR / "16_shanghairanking_2026_page.png"
                page.screenshot(path=str(shot))
                print(f"{year} 年页面截图已保存：{shot.name}")

            print(f"\n{year} 年：共提取 {len(records)} 条，主榜前 {TOP_N} 名：")
            for rec in top_n:
                print(
                    f"  {rec['rank']:>2}  {pad(rec['school_cn'], 16)} "
                    f"{pad(rec['region'], 6)} {pad(rec['type'], 6)} {rec['score']:>7}"
                )

        context.close()
        browser.close()

    # 落盘：2026 全量首页 30 条、2026 前 10、2020—2026 各年前 10
    focus_all_csv = OUTPUT_DIR / "shanghairanking_2026_all.csv"
    focus_top10_csv = OUTPUT_DIR / "shanghairanking_2026_top10.csv"
    years_top10_csv = OUTPUT_DIR / "shanghairanking_2020_2026_top10.csv"
    write_csv(focus_all_csv, focus_records)
    write_csv(focus_top10_csv, focus_records[:TOP_N])
    years_top10 = []
    for year in RANKING_YEARS:
        years_top10.extend([r for r in all_records if r["year"] == year][:TOP_N])
    write_csv(years_top10_csv, years_top10)

    print("\n结果文件：")
    print(f"  {focus_all_csv.name}                 {len(focus_records)} 条")
    print(f"  {focus_top10_csv.name}               {len(focus_records[:TOP_N])} 条")
    print(f"  {years_top10_csv.name}  {len(years_top10)} 条")

    # 与实验指导书表4 核对 2026 主榜前 10 名
    actual = [r["school_cn"] for r in focus_records[:TOP_N]]
    matched = sum(1 for a, b in zip(actual, EXPECTED_2026_TOP10) if a == b)
    print(f"\n与指导书表4 核对 2026 前 10 名：{matched}/{TOP_N} 一致")
    if matched != TOP_N:
        print("  实际：", "、".join(actual))
        print("  预期：", "、".join(EXPECTED_2026_TOP10))
    else:
        print("  排名、学校名称与指导书表4 完全一致。")

    print("\n[结论] 通过等待 table 与 tbody 行出现，成功采集到 JS 动态渲染的排名数据。")
    return f"2026 前10 已保存，2020—2026 共 {len(years_top10)} 条"


def main() -> None:
    ensure_dirs()
    with capture_log("run_task6.txt"):
        run()


if __name__ == "__main__":
    main()
