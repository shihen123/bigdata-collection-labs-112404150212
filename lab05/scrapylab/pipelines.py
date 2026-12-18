# -*- coding: utf-8 -*-
"""
实验5 Scrapy 框架实践 —— Pipeline 数据存储

CsvPipeline 把爬虫 yield 出来的 Item 按类型写入 output/ 下的 CSV 文件：
    ShellsItem  -> output/fangke.csv   （字段：house, address, price）
    TangshiItem -> output/tangshi.csv  （字段：title, author, dynasty, category, content, translation, link）

文件使用 utf-8-sig 编码（Excel 直接打开不乱码），每次运行爬虫时覆盖重写。
"""

import csv
from pathlib import Path

from itemadapter import ItemAdapter

# Item 类名 -> (输出文件名, 字段顺序)
EXPORT_TABLES = {
    "ShellsItem": ("fangke.csv", ["house", "address", "price"]),
    "TangshiItem": (
        "tangshi.csv",
        ["title", "author", "dynasty", "category", "content", "translation", "link"],
    ),
}


class CsvPipeline:
    """把 Item 逐条写入 CSV 的管道，实现数据持久化存储。"""

    def __init__(self, output_dir):
        self.output_dir = Path(output_dir)
        self.handles = {}   # 类名 -> [file_handle, csv_writer, path, count]
        self.crawler = None

    @classmethod
    def from_crawler(cls, crawler):
        pipeline = cls(crawler.settings.get("OUTPUT_DIR"))
        pipeline.crawler = crawler
        return pipeline

    def open_spider(self):
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _writer_for(self, cls_name):
        if cls_name not in self.handles:
            filename, fieldnames = EXPORT_TABLES[cls_name]
            path = self.output_dir / filename
            fh = open(path, "w", encoding="utf-8-sig", newline="")
            writer = csv.DictWriter(fh, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            self.handles[cls_name] = [fh, writer, path, 0]
        return self.handles[cls_name]

    def process_item(self, item):
        cls_name = type(item).__name__
        if cls_name not in EXPORT_TABLES:
            return item
        entry = self._writer_for(cls_name)
        row = ItemAdapter(item).asdict()
        # 压缩空白与换行，保证一条记录占一行
        for k, v in row.items():
            if isinstance(v, str):
                row[k] = " ".join(v.split())
        entry[1].writerow(row)
        entry[3] += 1
        return item

    def close_spider(self):
        spider = getattr(self.crawler, "spider", None)
        for cls_name, (fh, _writer, path, count) in self.handles.items():
            fh.close()
            if spider is not None:
                spider.logger.info("CsvPipeline: %s -> %s (%d 条)", cls_name, path, count)
        self.handles.clear()
