# -*- coding: utf-8 -*-
"""把实验代码与抓取结果渲染成报告用的证据图

用法：python make_shots.py
生成到 images/：
    01_code_selenium.png   驱动浏览器 + 自动检索 / 鼠标翻页的代码
    03_code_parser.png     解析数据的代码
    05_code_save.png       数据存储的代码
    07_csv_data.png        存储到文件中的数据内容

代码截图直接取用源码（inspect.getsource），保证与仓库中的代码逐字一致；
数据截图直接读取 output/ 下的 CSV，保证与运行结果一致。
"""

from __future__ import annotations

import csv
import inspect
import os
import re
import sys

from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

IMAGE_DIR = os.path.join(BASE_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

MONO = r"C:\Windows\Fonts\consola.ttf"
MONO_B = r"C:\Windows\Fonts\consolab.ttf"
CJK = r"C:\Windows\Fonts\msyh.ttc"
CJK_B = r"C:\Windows\Fonts\msyhbd.ttc"

# VS Code Dark+ 配色
BG = (30, 30, 30)
BAR = (45, 45, 48)
FG = (212, 212, 212)
LINENO = (133, 133, 133)
C_KEYWORD = (86, 156, 214)
C_STRING = (206, 145, 120)
C_COMMENT = (106, 153, 85)
C_NUMBER = (181, 206, 168)
C_DEF = (220, 220, 170)
C_BUILTIN = (78, 201, 176)

KEYWORDS = {
    "import", "from", "as", "if", "else", "elif", "for", "in", "while", "def",
    "return", "try", "except", "finally", "pass", "with", "and", "or", "not",
    "None", "True", "False", "lambda", "class", "break", "continue", "raise",
}
BUILTINS = {
    "print", "len", "open", "range", "str", "int", "float", "list", "dict",
    "set", "sum", "super", "self", "isinstance", "enumerate", "zip",
}

TOKEN_RE = re.compile(
    r"(?P<comment>#.*$)"
    r"|(?P<string>(?<![\w'])(?:\"\"\"[\s\S]*?\"\"\"|f\"[^\"\n]*\"|f'[^'\n]*'|\"[^\"\n]*\"|'[^'\n]*'))"
    r"|(?P<name>[A-Za-z_]\w*)"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)",
    re.M,
)


class Grid:
    """等宽排版：ASCII 字符占 1 格，中日韩字符占 2 格，保证注释能对齐。"""

    def __init__(self, size: int):
        self.mono = ImageFont.truetype(MONO, size)
        self.mono_b = ImageFont.truetype(MONO_B, size)
        self.cjk = ImageFont.truetype(CJK, size)
        self.cell = self.mono.getlength("M")
        self.line_h = int(size * 1.6)

    def width(self, text: str) -> float:
        return sum(2 if ord(c) > 127 else 1 for c in text) * self.cell

    def draw(self, d, x, y, text, fill):
        for ch in text:
            if ord(ch) > 127:
                d.text((x, y), ch, font=self.cjk, fill=fill)
                x += 2 * self.cell
            else:
                d.text((x, y), ch, font=self.mono, fill=fill)
                x += self.cell


def tokenize(line: str):
    """把一行代码切成 [(片段, 颜色), ...]，用于上色。"""
    out, pos = [], 0
    for m in TOKEN_RE.finditer(line):
        if m.start() > pos:
            out.append((line[pos:m.start()], FG))
        text = m.group(0)
        if m.lastgroup == "comment":
            out.append((text, C_COMMENT))
        elif m.lastgroup == "string":
            out.append((text, C_STRING))
        elif m.lastgroup == "number":
            out.append((text, C_NUMBER))
        else:
            if text in KEYWORDS:
                out.append((text, C_KEYWORD))
            elif text in BUILTINS:
                out.append((text, C_BUILTIN))
            elif line[: m.start()].rstrip().endswith("def"):
                out.append((text, C_DEF))
            else:
                out.append((text, FG))
        pos = m.end()
    if pos < len(line):
        out.append((line[pos:], FG))
    return out


def render_code(sections, filename: str, size: int = 14, pad: int = 26):
    """sections = [(文件标题, [代码行]), ...]，渲染成带标题栏的深色代码图。"""
    grid = Grid(size)
    bar_h, gap = 46, 18
    # 计算画布尺寸
    max_cells = 0
    for _, lines in sections:
        for ln in lines:
            max_cells = max(max_cells, sum(2 if ord(c) > 127 else 1 for c in ln))
    code_w = int(max_cells * grid.cell) + pad * 2 + int(4.2 * grid.cell)   # 预留行号宽度
    total_h = pad
    for _, lines in sections:
        total_h += bar_h + len(lines) * grid.line_h + gap
    total_h += pad

    img = Image.new("RGB", (code_w, total_h), BG)
    d = ImageDraw.Draw(img)
    f_bar = ImageFont.truetype(CJK_B, 15)

    y = pad
    for title, lines in sections:
        d.rectangle([0, y, code_w, y + bar_h], fill=BAR)
        d.text((pad, y + 13), title, font=f_bar, fill=(215, 215, 215))
        y += bar_h
        for i, line in enumerate(lines, 1):
            d.text((pad, y), f"{i:>3}", font=grid.mono, fill=LINENO)
            x = pad + 4.2 * grid.cell
            for text, color in tokenize(line):
                grid.draw(d, x, y, text, color)
                x += grid.width(text)
            y += grid.line_h
        y += gap

    path = os.path.join(IMAGE_DIR, filename)
    img.save(path)
    print(f"  {filename}  {img.width}x{img.height}")
    return path


def read_csv_rows(name: str, limit: int):
    path = os.path.join(OUTPUT_DIR, name)
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    return rows[0], rows[1:1 + limit]


def render_table(blocks, filename: str, size: int = 14):
    """blocks = [(标题, 表头, 数据行), ...]，渲染成表格样式的浅色数据图。"""
    f = ImageFont.truetype(CJK, size)
    fb = ImageFont.truetype(CJK_B, size)
    f_title = ImageFont.truetype(CJK_B, 15)
    row_h, pad, bar_h = int(size * 2.1), 18, 40

    # 每张表单独计算列宽，避免列数不同的表互相影响
    block_widths = []
    for _, header, rows in blocks:
        widths = []
        for r in [header] + rows:
            for i, cell in enumerate(r):
                w = f.getlength(cell) + 28
                if len(widths) <= i:
                    widths.append(w)
                else:
                    widths[i] = max(widths[i], w)
        block_widths.append(widths)

    canvas_w = int(max(sum(w) for w in block_widths)) + pad * 2
    total_h = pad
    for _, header, rows in blocks:
        total_h += bar_h + row_h * (len(rows) + 1) + pad
    total_h += pad
    img = Image.new("RGB", (canvas_w, total_h), (255, 255, 255))
    d = ImageDraw.Draw(img)

    y = pad
    for (title, header, rows), widths in zip(blocks, block_widths):
        table_w = int(sum(widths))
        d.text((pad, y), title, font=f_title, fill=(31, 35, 40))
        y += bar_h
        for ri, row in enumerate([header] + rows):
            fill = (243, 244, 246) if ri == 0 else ((255, 255, 255) if ri % 2 else (250, 251, 252))
            d.rectangle([pad, y, pad + table_w, y + row_h], fill=fill)
            x = pad
            for ci, cell in enumerate(row):
                font = fb if ri == 0 else f
                d.text((x + 12, y + (row_h - size) // 2 - 2), cell, font=font, fill=(31, 35, 40))
                x += widths[ci]
            d.line([pad, y, pad + table_w, y], fill=(208, 215, 222))
            y += row_h
        d.line([pad, y, pad + table_w, y], fill=(208, 215, 222))
        # 竖线
        x = pad
        for w in widths:
            d.line([x, y - row_h * (len(rows) + 1), x, y], fill=(208, 215, 222))
            x += w
        d.line([pad + table_w, y - row_h * (len(rows) + 1), pad + table_w, y], fill=(208, 215, 222))
        y += pad

    path = os.path.join(IMAGE_DIR, filename)
    img.save(path)
    print(f"  {filename}  {img.width}x{img.height}")
    return path


def main():
    os.makedirs(IMAGE_DIR, exist_ok=True)

    import case1_baidu_search as c1
    import case2_shanghairanking as c2
    import driver_utils
    import storage

    print("生成代码截图：")
    render_code(
        [
            ("lab04/driver_utils.py   create_driver()  启动 Edge 与驱动",
             inspect.getsource(driver_utils.create_driver).rstrip().split("\n")),
            ("lab04/case1_baidu_search.py   open_and_search()  打开首页、输入关键词、提交检索",
             inspect.getsource(c1.open_and_search).rstrip().split("\n")),
        ],
        "01_code_selenium.png",
    )

    render_code(
        [("lab04/case2_shanghairanking.py   click_next_page()  模拟鼠标翻页",
          inspect.getsource(c2.click_next_page).rstrip().split("\n"))],
        "08_code_paging.png",
    )

    render_code(
        [
            ("lab04/case1_baidu_search.py   parser()  解析检索结果",
             inspect.getsource(c1.parser).rstrip().split("\n")),
            ("lab04/case2_shanghairanking.py   parse_table()  解析排名表格",
             inspect.getsource(c2.parse_table).rstrip().split("\n")),
        ],
        "03_code_parser.png",
    )

    render_code(
        [("lab04/storage.py   save_csv()  写入 CSV 文件",
          inspect.getsource(storage.save_csv).rstrip().split("\n"))],
        "05_code_save.png",
    )

    print("生成数据截图：")
    h1, rows1 = read_csv_rows("shanghairanking.csv", 12)
    h2, rows2 = read_csv_rows("baidu_results.csv", 8)
    render_table(
        [
            ("output/shanghairanking.csv   （共 589 条，此处显示前 12 条）", h1, rows1),
            ("output/baidu_results.csv   （共 8 条）", h2, [[a[:26] + ("…" if len(a) > 26 else "") for a in r] for r in rows2]),
        ],
        "07_csv_data.png",
    )
    print("完成")


if __name__ == "__main__":
    main()
