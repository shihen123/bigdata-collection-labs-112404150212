# -*- coding: utf-8 -*-
"""
案例1：贝壳网（bspider 教学镜像）房源信息爬取

目标站点：http://www.bspider.top/fangke
启动命令：scrapy crawl shell      （爬虫名必须与 name = "shell" 一致）

页面结构与 XPath 说明（房源列表页 /fangke/pgN）：
    <li class="resblock-list ...">                  -> //li[contains(@class,"resblock-list")]
      <div class="resblock-desc-wrapper">
        <div class="resblock-name">
          <a class="name ">华南城巴南华府</a>       -> 楼盘名称 house（class 带尾随空格）
        <a class="resblock-location">                  -> 楼盘地址 address
          <i class="icon location-icon"></i>巴南/龙洲湾/...
        <div class="resblock-price">
          <div class="main-price">
            <span class="number">10000</span>          -> 均价数字
            <span class="desc"> 元/㎡(均价)</span>     -> 单位 / 说明

分页说明：
    页面底部“下一页”是 javascript:; 伪链接，分页条只渲染 pg1~pg10；
    但 /fangke/pgN 规律有效（实测 pg1~pg100 共 1805 条，pg101 起重复最后一页）。
    因此按页码顺序构造后续页请求，最多抓取 FANGKE_MAX_PAGES（默认 100）页。
"""

import re

import scrapy

from scrapylab.items import ShellsItem


class ShellSpider(scrapy.Spider):
    name = "shell"                               # 启动命令：scrapy crawl shell
    allowed_domains = ["www.bspider.top"]        # 重定向后仍是同一域名
    start_urls = ["http://www.bspider.top/fangke"]  # 301 -> /fangke/ -> 302 -> /fangke/pg1

    def __init__(self, max_pages=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 支持命令行覆盖：scrapy crawl shell -a max_pages=10
        self.max_pages = int(max_pages) if max_pages else None

    @staticmethod
    def _clean(parts):
        """合并文本节点并清理多余空白字符。"""
        return " ".join(p.strip() for p in parts if p and p.strip()).strip()

    def parse(self, response):
        """
        列表页解析回调：
        1) 用 XPath 定位所有 li.resblock-list 节点并循环处理；
        2) 每个节点提取 house / address / price 封装为 ShellsItem；
        3) 构造下一页请求，直到达到最大页数或页面没有房源。
        """
        max_pages = self.max_pages or self.settings.getint("FANGKE_MAX_PAGES", 100)
        page = response.meta.get("page", 1)

        # 1) 定位房源列表节点，循环遍历每一条房源
        nodes = response.xpath('//li[contains(@class, "resblock-list")]')
        self.logger.info("解析第 %d 页 %s：发现 %d 条房源", page, response.url, len(nodes))

        for node in nodes:
            wrapper = './div[@class="resblock-desc-wrapper"]'

            # 2) 楼盘名称：resblock-name 下 a.name 的文本（class 带尾随空格用 contains）
            name_xpath = (wrapper + '/div[@class="resblock-name"]'
                          '/a[contains(@class,"name")]/text()')
            house = node.xpath(name_xpath).get()
            if not house:   # 兜底：图片链接的 title 属性
                house = node.xpath('./a[@class="resblock-img-wrapper"]/@title').get()

            # 3) 楼盘地址：a.resblock-location 文本（区域/板块/具体位置）
            loc_xpath = wrapper + '/a[@class="resblock-location"]'
            address = self._clean(node.xpath(loc_xpath + '//text()').getall())
            if not address:   # 兜底：链接的 title 属性
                address = node.xpath(loc_xpath + '/@title').get()

            # 4) 房价：span.number 均价数字 + span.desc 单位说明；缺失记为“价格待定”
            price_box = node.xpath(wrapper + '/div[@class="resblock-price"]')
            number = price_box.xpath(
                './/div[@class="main-price"]//span[@class="number"]/text()').get()
            desc = self._clean(price_box.xpath(
                './/div[@class="main-price"]//span[@class="desc"]//text()').getall())
            price = "价格待定" if not number else f"{number.strip()}{desc}"

            yield ShellsItem(
                house=(house or "").strip(),
                address=(address or "").strip(),
                price=re.sub(r"\s+", "", price) if price != "价格待定" else price,
            )

        # 5) 翻页：页面“下一页”为 javascript:; 伪链接，按 /fangke/pgN 规律构造请求
        if nodes and page < max_pages:
            next_page = page + 1
            self.logger.info("翻页 -> http://www.bspider.top/fangke/pg%d", next_page)
            yield scrapy.Request(
                url=f"http://www.bspider.top/fangke/pg{next_page}",
                callback=self.parse,
                meta={"page": next_page},
                dont_filter=True,
            )
