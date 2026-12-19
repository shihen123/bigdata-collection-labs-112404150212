# -*- coding: utf-8 -*-
"""把 lab06/output 中真实的 CSV 结果渲染成报告用数据预览图。

用法：先运行 main.py 生成 output/*.csv，再运行 python make_shots.py。
生成到 images/：
    10_req4_ranking_table.png   商品总销量排名 Top 15（读取 output/商品总销量排名.csv）
    11_output_csv_files.png     output/ 结果 CSV 文件清单（真实行数、列数、大小）

说明：代码与运行结果截图由 PyCharm 真实界面截取；本脚本只负责将 CSV 数据
      渲染成清晰易读的表格图，图中数据全部直接来自 output/ 下的实际文件。
"""

from __future__ import annotations

import csv
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from config import CSV_ENCODING, OUTPUT_DIR

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "images"
IMAGE_DIR.mkdir(exist_ok=True)

CJK = r"C:\Windows\Fonts\msyh.ttc"
CJK_B = r"C:\Windows\Fonts\msyhbd.ttc"

BG = (255, 255, 255)
TITLE = (17, 24, 39)
SUB = (92, 105, 122)
LINE = (218, 224, 232)
HEAD_BG = (31, 111, 235)
HEAD_FG = (255, 255, 255)
ROW_A = (255, 255, 255)
ROW_B = (244, 247, 251)
ACCENT = (31, 111, 235)


def read_csv(name: str):
    path = OUTPUT_DIR / name
    with open(path, newline="", encoding=CSV_ENCODING) as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:]


def fmt_size(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1024 * 1024:
        return f"{n / 1024:.1f} KB"
    return f"{n / 1024 / 1024:.2f} MB"


def render_table(title, subtitle, headers, rows, filename, col_align, footer=None,
                 body_size=22, pad_x=34, row_h=56, canvas_w=1480):
    """通用表格渲染：col_align 为每列对齐方式 'l'/'r'/'c'。"""
    f_title = ImageFont.truetype(CJK_B, 34)
    f_sub = ImageFont.truetype(CJK, 19)
    f_head = ImageFont.truetype(CJK_B, 21)
    f_cell = ImageFont.truetype(CJK, body_size)
    f_foot = ImageFont.truetype(CJK, 19)

    measure = ImageFont.truetype(CJK, body_size)
    col_w = []
    for i, h in enumerate(headers):
        w = f_head.getlength(h)
        for r in rows:
            w = max(w, measure.getlength(r[i]))
        col_w.append(int(w) + 44)
    table_w = max(sum(col_w), canvas_w - pad_x * 2)
    if table_w > sum(col_w):
        extra = (table_w - sum(col_w)) / len(col_w)
        col_w = [int(w + extra) for w in col_w]
    # 保证首列居中/左对齐有足够空间
    total_w = sum(col_w) + pad_x * 2

    top = 34
    title_h = 54
    sub_h = 40
    head_h = 58
    body_h = row_h * len(rows)
    foot_h = 66 if footer else 20
    total_h = top + title_h + sub_h + head_h + body_h + foot_h + 28

    img = Image.new("RGB", (total_w, total_h), BG)
    d = ImageDraw.Draw(img)

    d.text((pad_x, top), title, font=f_title, fill=TITLE)
    d.text((pad_x, top + title_h), subtitle, font=f_sub, fill=SUB)

    y = top + title_h + sub_h
    x = pad_x
    # 表头
    d.rounded_rectangle([pad_x, y, pad_x + table_w, y + head_h], radius=8, fill=HEAD_BG)
    d.rectangle([pad_x, y + head_h // 2, pad_x + table_w, y + head_h], fill=HEAD_BG)
    for i, h in enumerate(headers):
        tw = f_head.getlength(h)
        if col_align[i] == "r":
            tx = x + col_w[i] - 22 - tw
        elif col_align[i] == "c":
            tx = x + (col_w[i] - tw) / 2
        else:
            tx = x + 22
        d.text((tx, y + (head_h - 26) / 2 - 2), h, font=f_head, fill=HEAD_FG)
        x += col_w[i]
    y += head_h

    # 数据行
    for ri, row in enumerate(rows):
        fill = ROW_A if ri % 2 == 0 else ROW_B
        d.rectangle([pad_x, y, pad_x + table_w, y + row_h], fill=fill)
        d.line([pad_x, y + row_h, pad_x + table_w, y + row_h], fill=LINE, width=1)
        x = pad_x
        for ci, cell in enumerate(row):
            tw = f_cell.getlength(cell)
            if col_align[ci] == "r":
                tx = x + col_w[ci] - 22 - tw
            elif col_align[ci] == "c":
                tx = x + (col_w[ci] - tw) / 2
            else:
                tx = x + 22
            color = ACCENT if (ci == 0 and ri < 3) else TITLE
            font = ImageFont.truetype(CJK_B, body_size) if (ci == 0 and ri < 3) else f_cell
            d.text((tx, y + (row_h - body_size) / 2 - 4), cell, font=font, fill=color)
            x += col_w[ci]
        y += row_h

    # 外框与列分隔线
    d.rectangle([pad_x, top + title_h + sub_h, pad_x + table_w, y], outline=LINE, width=1)
    x = pad_x
    for w in col_w[:-1]:
        x += w
        d.line([x, top + title_h + sub_h + head_h, x, y], fill=LINE, width=1)

    # 表脚
    y += 6
    if footer:
        d.text((pad_x + 4, y + 14), footer, font=f_foot, fill=SUB)

    out_path = IMAGE_DIR / filename
    img.save(out_path)
    print(f"  {filename}  {img.width}x{img.height}")
    return out_path


def main():
    # 1) 商品总销量排名 Top 15（要求4 真实结果）
    header, all_rows = read_csv("商品总销量排名.csv")
    top15 = all_rows[:15]
    total_qty = sum(float(r[2]) for r in all_rows)
    render_table(
        "要求4  商品总销量排名 Top 15",
        "数据来源：lab06/output/商品总销量排名.csv（商品名称分组求和后按总销量降序）",
        ["排名", "商品名称", "总销量"],
        [[r[0], r[1], f"{float(r[2]):.0f}"] for r in top15],
        "10_req4_ranking_table.png",
        col_align=["c", "l", "r"],
        footer=f"共 {len(all_rows)} 种商品，总销量合计 {total_qty:.0f}；完整 88 行见 output/商品总销量排名.csv",
    )

    # 2) output/ 结果 CSV 文件清单
    specs = [
        ("清洗后数据.csv", "要求1：dropna() 后数据（6533 条）"),
        ("实收金额统计.csv", "要求2：实收金额 5 项统计指标"),
        ("销售明细_含单价折扣.csv", "要求3：新增“单价”“折扣”两列"),
        ("商品总销量排名.csv", "要求4：88 种商品总销量降序排名"),
    ]
    rows = []
    for name, desc in specs:
        p = OUTPUT_DIR / name
        # 真实统计行数（含表头）与列数
        with open(p, newline="", encoding=CSV_ENCODING) as f:
            lines = list(csv.reader(f))
        rows.append([name, str(len(lines) - 1), str(len(lines[0])),
                     fmt_size(p.stat().st_size), desc])
    render_table(
        "lab06/output  结果文件清单",
        f"目录：lab06/output（运行 main.py 生成；统计截至脚本执行时）",
        ["文件名", "数据行数", "列数", "大小", "内容说明"],
        rows,
        "11_output_csv_files.png",
        col_align=["l", "r", "c", "r", "l"],
        footer="另有运行日志 run_req1.txt ~ run_req4.txt、run_all.txt 保存在 output/，记录完整控制台输出。",
    )


if __name__ == "__main__":
    main()
