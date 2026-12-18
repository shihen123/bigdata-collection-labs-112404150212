# -*- coding: utf-8 -*-
"""
案例2：古诗文网《唐诗三百首》爬取

目标站点：http://www.bspider.top/gushiwen/ts
启动命令：scrapy crawl gushiwen

两级页面解析：
1) 列表页 /gushiwen/ts/：
   <div class="typecont">
     <div class="bookMl"><strong>五言绝句</strong></div>            -> 体裁 category
     <span><a href="/gushiwen/ts/shiwenv_xxx">行宫</a>(元稹)</span> -> 标题 + 详情链接
   </div>
   对每个详情链接 yield 一个 Request，回调 parse_detail。

2) 详情页 /gushiwen/ts/shiwenv_xxx：
   <div id="sonsyuanwen">
     <div class="cont">
       <h1>静夜思</h1>                                          -> 标题
       <p class="source"><a>李白</a> <a>〔唐代〕</a></p>        -> 作者 / 朝代
       <div class="contson" id="contsoncxxx"><p>床前明月光...<br>...</p></div> -> 正文
   <div class="contyishang"><p>译文<br>...<br>注释<br>...</p>   -> 译文（截到“注释”前）
"""

import scrapy

from scrapylab.items import TangshiItem


class GushiwenSpider(scrapy.Spider):
    name = "gushiwen"                              # 启动命令：scrapy crawl gushiwen
    allowed_domains = ["www.bspider.top"]
    start_urls = ["http://www.bspider.top/gushiwen/ts"]  # 301 -> /gushiwen/ts/

    @staticmethod
    def _clean(text):
        return " ".join((text or "").split())

    def parse(self, response):
        """列表页：按体裁分组提取每首诗的标题与详情页链接。"""
        blocks = response.xpath('//div[@class="sons"]//div[@class="typecont"]')
        count = 0
        for block in blocks:
            # 体裁分类：五言绝句 / 七言绝句 / 五言律诗 / 乐府 ……
            category = self._clean(
                block.xpath('./div[@class="bookMl"]/strong/text()').get())
            for a in block.xpath('./span/a[contains(@href, "/gushiwen/ts/")]'):
                title = self._clean(a.xpath('./text()').get())
                href = a.xpath('./@href').get()
                count += 1
                yield scrapy.Request(
                    url=response.urljoin(href),
                    callback=self.parse_detail,
                    meta={"category": category, "title": title},
                )
        self.logger.info("唐诗列表页 %s：共发现 %d 首", response.url, count)

    def parse_detail(self, response):
        """详情页：提取标题、作者、朝代、正文、译文，组装为 TangshiItem。"""
        title = self._clean(
            response.xpath('//div[@id="sonsyuanwen"]//h1/text()').get())
        if not title:
            title = response.meta.get("title", "")

        # 作者、朝代：详情页 p.source 下第 1、2 个 a 标签
        source = '//div[@id="sonsyuanwen"]//p[@class="source"]'
        author = self._clean(response.xpath(source + '/a[1]/text()').get())
        dynasty = self._clean(response.xpath(source + '/a[2]/text()').get())
        dynasty = dynasty.strip("〔〕[] ")

        # 正文：主诗区块 #sonsyuanwen 内第一个 div.contson（id="contson"+诗文id）
        # 页面底部还有推荐诗文的同前缀节点，必须限定范围避免混入他诗
        content = "".join(
            t.strip()
            for t in response.xpath(
                '//div[@id="sonsyuanwen"]'
                '//div[contains(@class, "contson")][1]//text()'
            ).getall()
            if t.strip()
        )

        # 译文：第一个“译文及注释”区块的首段，去掉“译文”并在“注释”处截断
        raw = "".join(response.xpath(
            '(//div[contains(@class, "contyishang")])[1]/p[1]//text()').getall())
        raw = raw.replace("译文", "", 1).strip()
        translation = raw.split("注释", 1)[0].strip()

        yield TangshiItem(
            title=title,
            author=author,
            dynasty=dynasty,
            category=response.meta.get("category", ""),
            content=content,
            translation=translation,
            link=response.url,
        )
