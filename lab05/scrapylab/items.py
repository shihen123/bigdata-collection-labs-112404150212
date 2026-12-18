# -*- coding: utf-8 -*-
"""
实验5 Scrapy 框架实践 —— Item 定义

- ShellsItem：案例1 贝壳网（bspider 镜像）房源信息，字段为 house / address / price
- TangshiItem：案例2 古诗文网《唐诗三百首》，字段为标题、作者、朝代、分类、正文、译文、链接
"""

import scrapy


class ShellsItem(scrapy.Item):
    """案例1：一条房源信息（对应页面中一个 li.resblock-list 节点）"""

    house = scrapy.Field()    # 楼盘名称
    address = scrapy.Field()  # 楼盘地址（区域/板块/具体位置）
    price = scrapy.Field()    # 房价（均价，如 10000元/㎡(均价)）


class TangshiItem(scrapy.Item):
    """案例2：一首唐诗（列表页给出标题/分类/详情链接，详情页补全作者与正文）"""

    title = scrapy.Field()        # 诗题
    author = scrapy.Field()       # 作者
    dynasty = scrapy.Field()      # 朝代（如 唐代）
    category = scrapy.Field()     # 体裁分类（五言绝句/七言律诗/乐府……）
    content = scrapy.Field()      # 诗文正文
    translation = scrapy.Field()  # 译文（页面“译文及注释”中的译文部分）
    link = scrapy.Field()         # 详情页地址
