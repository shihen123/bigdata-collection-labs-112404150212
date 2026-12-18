# 实验5 Scrapy 框架实践 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 案例1：第7.4节 贝壳网房源信息爬取（P178）
- 案例2：第7.5节 古诗文网唐诗三百首爬取（P185）

## 一、实验目的与要求

1. 理解 Scrapy 爬虫框架的项目结构（`spiders`、`items.py`、`pipelines.py`、`settings.py`），掌握 Scrapy 项目的创建与运行流程；
2. 学会编写 Spider 类，配置 `name`、`allowed_domains`、`start_urls`；
3. 掌握 XPath 表达式，在 `parse` 回调中定位页面列表节点，循环提取结构化数据并调用 `.get().strip()` 清洗空白；
4. 学会自定义 Item（`ShellsItem`、`TangshiItem`），封装字段实现结构化存储；
5. 掌握 `scrapy crawl <name>` 启动命令，能排查爬虫名称不匹配等加载错误；
6. 代码添加注释、标注 XPath 路径，能区分【爬虫加载阶段错误】与【网页解析阶段错误】。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 开发语言 | Python 3.10.8（C 盘已有解释器 `C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 第三方库 | scrapy 2.19.0（`requirements.txt`：`scrapy>=2.19.0`） |
| 编辑器 | PyCharm 2026.2.3（已配置 `.idea` 解释器与运行配置） |
| 操作系统 | Windows |
| 目标站点 | <http://www.bspider.top/fangke>、<http://www.bspider.top/gushiwen/ts> |

## 三、实验内容与完成情况

### 1. 第7.4节 案例1 贝壳网房源信息爬取 P178

**目标与数据要求**：创建 Scrapy 项目，在 `spiders/` 下新建 `shell.py`，定义爬虫类 `name='shell'`；`parse()` 中用 XPath 定位 `li.resblock-list` 列表节点，循环提取楼盘名称 `house`、楼盘地址 `address`、房价 `price`，封装为 `ShellsItem`，经 Pipeline 保存为 CSV。

**站点验证**：`GET /fangke` → 301 `/fangke/` → 302 `/fangke/pg1`，HTTP 200，页面约 49 KB，单页 10 条房源；robots.txt 对 `User-agent: *` 为 `Allow: /`。站点偶发 20~30 s 慢响应，因此设置 `DOWNLOAD_TIMEOUT=45`、重试 3 次并开启自动限速。

![图1 目标站点1 房源列表页](images/01_fangke_page.png)

**关键代码**（完整源码见 `scrapylab/spiders/shell.py`）：

```python
nodes = response.xpath('//li[contains(@class, "resblock-list")]')
for node in nodes:
    wrapper = './div[@class="resblock-desc-wrapper"]'
    name_xpath = (wrapper + '/div[@class="resblock-name"]'
                  '/a[contains(@class,"name")]/text()')
    house = node.xpath(name_xpath).get()
    loc_xpath = wrapper + '/a[@class="resblock-location"]'
    address = self._clean(node.xpath(loc_xpath + '//text()').getall())
    price_box = node.xpath(wrapper + '/div[@class="resblock-price"]')
    number = price_box.xpath(
        './/div[@class="main-price"]//span[@class="number"]/text()').get()
    desc = self._clean(price_box.xpath(
        './/div[@class="main-price"]//span[@class="desc"]//text()').getall())
    price = "价格待定" if not number else f"{number.strip()}{desc}"
    yield ShellsItem(house=(house or "").strip(),
                     address=(address or "").strip(),
                     price=re.sub(r"\s+", "", price))
# 翻页：按 /fangke/pgN 规律构造下一页请求，最多 100 页
if nodes and page < max_pages:
    yield scrapy.Request(f"http://www.bspider.top/fangke/pg{page + 1}",
                         callback=self.parse, meta={"page": page + 1},
                         dont_filter=True)
```

**运行结果**：`scrapy crawl shell` 共抓取 100 页、**1805 条**房源，写入 `output/fangke.csv`（UTF-8-SIG，字段 `house,address,price`）；三列空值数均为 0，其中明确报价 1285 条、价格待定 520 条，覆盖 1236 个楼盘。

![图2 shell 运行中](images/03_shell_running.png)

![图3 shell 运行完成统计](images/03_shell_done.png)

![图4 fangke.csv 结果预览](images/04_fangke_csv.png)

### 2. 第7.5节 案例2 古诗文网唐诗三百首爬取 P185

**目标与数据要求**：爬取《唐诗三百首》栏目全部唐诗。列表页 7 个体裁分组（五言绝句、七言绝句、五言律诗、七言律诗、五言古诗、七言古诗、乐府）共 320 首；按“列表页 → 详情页”两级解析，提取标题、作者、朝代、体裁、正文、译文、链接，封装为 `TangshiItem` 写入 CSV。验收线：至少 10 首唐诗具备完整标题、作者、正文。

**站点验证**：`GET /gushiwen/ts` → 301 `/gushiwen/ts/`，HTTP 200，页面约 41 KB，列表页 7 个 `div.typecont`、320 条详情链接；详情页含 `h1` 标题、`p.source` 作者/朝代、`div.contson` 正文和“译文及注释”区块，可正常爬取。

![图7 古诗文网唐诗三百首列表页](images/02_gushiwen_page.png)

**关键代码**（完整源码见 `scrapylab/spiders/gushiwen.py`）：

```python
def parse(self, response):           # 列表页：按体裁分组提取 320 首
    blocks = response.xpath('//div[@class="sons"]//div[@class="typecont"]')
    for block in blocks:
        category = block.xpath('./div[@class="bookMl"]/strong/text()').get()
        links = block.xpath('./span/a[contains(@href, "/gushiwen/ts/")]')
        for a in links:
            yield scrapy.Request(
                url=response.urljoin(a.xpath('./@href').get()),
                callback=self.parse_detail,
                meta={"category": category.strip(),
                      "title": a.xpath('./text()').get()})

def parse_detail(self, response):    # 详情页：提取标题、作者、朝代、正文、译文
    title = response.xpath('//div[@id="sonsyuanwen"]//h1/text()').get()
    source = '//div[@id="sonsyuanwen"]//p[@class="source"]'
    author = response.xpath(source + '/a[1]/text()').get()
    dynasty = response.xpath(source + '/a[2]/text()').get().strip('〔〕[] ')
    content = "".join(t.strip() for t in response.xpath(
        '//div[@id="sonsyuanwen"]'
        '//div[contains(@class, "contson")][1]//text()').getall() if t.strip())
    raw = "".join(response.xpath(
        '(//div[contains(@class, "contyishang")])[1]/p[1]//text()').getall())
    translation = raw.replace("译文", "", 1).strip().split("注释", 1)[0].strip()
    yield TangshiItem(title=title.strip(), author=author.strip(),
                      dynasty=dynasty, category=response.meta["category"],
                      content=content, translation=translation, link=response.url)
```

**运行结果**：`scrapy crawl gushiwen` 共抓取 **320 首**，写入 `output/tangshi.csv`（字段 `title,author,dynasty,category,content,translation,link`）；标题、作者、正文、译文、链接空值数均为 0；4 次 `DownloadTimeoutError` 经重试后全部成功。体裁分布：五言律诗 80、七言律诗 53、七言绝句 51、乐府 44、五言古诗 35、五言绝句 29、七言古诗 28，合计 320 首。

![图8 gushiwen 运行中](images/06_gushiwen_running.png)

![图9 gushiwen 运行完成统计](images/06_gushiwen_done.png)

![图10 tangshi.csv 结果预览](images/07_tangshi_csv.png)

### 3. PyCharm 项目打开与运行

`lab05` 目录可直接在 PyCharm 中 `File → Open` 打开，解释器为 C 盘 Python 3.10.8；已提供 `main (shell + gushiwen)`、`crawl shell`、`crawl gushiwen` 三个运行配置。

![图5 PyCharm 打开 lab05 项目](images/08_pycharm_project.png)

![图6 PyCharm 查看 shell.py 源码](images/09_pycharm_shell_code.png)

## 四、遇到的问题和解决方法

1. **起始地址重定向**：`/fangke` → 301 `/fangke/` → 302 `/fangke/pg1`；`/gushiwen/ts` → 301 `/gushiwen/ts/`。保留原 `start_urls`，`allowed_domains=['www.bspider.top']`，由 Scrapy 自动跟随，日志通过 301/302 计数确认。
2. **站点慢响应与超时**：Cloudflare 代理下探测时多次 25~30 s 超时，古诗文抓取中出现 4 次 `DownloadTimeoutError`。调整 `DOWNLOAD_TIMEOUT=45`、`RETRY_TIMES=3`、`AUTOTHROTTLE_ENABLED=True`、并发 8、`DOWNLOAD_DELAY=0.3`，两次全量运行均正常结束。
3. **分页伪链接**：房源页“下一页”为 `javascript:;`，分页条只显示 pg1~pg10，且首页 `data-total-count=1000` 与实际不符。实测 pg1~pg100 有效（pg100 仅 8 条），pg101 起重复末页；改为按 `/fangke/pgN` 规律构造下一页请求，并以 `FANGKE_MAX_PAGES=100` 截止，得 1805 条不重复记录。
4. **楼盘名称为空**：实际 `class="name "` 带尾随空格，`a[@class="name"]` 精确匹配失败；改为 `a[contains(@class,"name")]` 并以图片链接 `@title` 兜底，1805 条名称全部非空。
5. **爬虫名称不匹配（加载阶段错误）**：`scrapy crawl shells` 直接抛出 `KeyError: 'Spider not found: shells'`，此时未发出请求、`parse()` 不会执行；用 `scrapy list` 核对名称为 `gushiwen`、`shell`，改为 `scrapy crawl shell`。而 `parse()` 内 XPath 错误、字段异常属解析阶段错误，会输出回调函数 Traceback。
6. **唐诗正文为空/混入他诗**：首轮 251 首正文为空、个别错位。详情页主正文为 `id="contson"+诗文id`，页面底部还有推荐诗文的同前缀节点；将 XPath 限定为 `//div[@id="sonsyuanwen"]//div[contains(@class,"contson")][1]//text()`，译文限定第一个 `contyishang` 的 `p[1]`；重跑后 320 首正文、译文全部正确。
7. **2 首无作者括号**：列表页两条只有诗题，作者统一改由详情页 `p.source` 第一个 `a` 提取，320 首作者齐全。
8. **Scrapy 2.19 接口变化与 CSV 编码**：Pipeline 方法去掉 `spider` 参数（通过 `crawler.spider` 取日志对象）、`RANDOMIZE_DOWNLOAD_DELAY` 改用 `DOWNLOAD_DELAY_JITTER`；CSV 使用 `utf-8-sig`，控制台 `chcp 65001`。
9. **环境准备**：C 盘 Python 3.10.8 初始无 scrapy，执行 `python -m pip install "scrapy>=2.11"` 安装 2.19.0；PyCharm 首次打开选择“信任项目”，解释器选择 C 盘 Python 3.10。

![图11 KeyError: Spider not found 报错](images/05_keyerror_shells.png)

## 五、未解决的问题

无未解决的技术问题。补充说明：

1. 案例1 按教材要求仅采集列表页的楼盘名称、地址、房价三个字段，未进入楼盘详情页抓取户型、总价等扩展字段；
2. 房源站首页标注总数 1000 与实测 100 页共 1805 条不一致，以实测 100 页为全集，避免 pg101+ 的重复数据。

## 六、本次实验用到的重要知识点或代码

1. **Scrapy 数据流**：Engine 调度 → Scheduler 请求队列 → Downloader（下载中间件）→ Spider 解析回调 → Item Pipeline 持久化；项目由 `scrapy.cfg`、`scrapylab/`（`items.py`、`pipelines.py`、`settings.py`、`spiders/`）组成。
2. **常用命令**：`scrapy startproject`、`scrapy genspider`、`scrapy list`、`scrapy crawl shell`、`scrapy crawl gushiwen`、`scrapy shell <url>`。
3. **两类错误**：
   - 加载阶段：`scrapy crawl <name>` 找不到对应爬虫 → `KeyError: 'Spider not found: xxx'`，不产生请求；模块导入/语法错误同属此阶段；
   - 解析阶段：已收到响应，`parse`/`parse_detail` 内 XPath 不匹配、字段为空、类型错误等，日志带回调 Traceback，可用 `scrapy shell` 验证。
4. **Item 与 Pipeline**：`scrapy.Field()` 声明字段；`process_item()` 逐条写入 CSV；`open_spider()`/`close_spider()` 管理目录与文件句柄；`utf-8-sig` 解决 Excel 乱码。
5. **XPath 要点**：`contains(@class,"...")` 模糊匹配；`.//text()` 取后代文本节点；`get()/getall()` 取单个/全部；`[1]` 限定首个匹配；`response.urljoin()` 拼接相对链接。
6. **settings.py 配置**：`ROBOTSTXT_OBEY`、`CONCURRENT_REQUESTS`、`DOWNLOAD_DELAY`、`DOWNLOAD_DELAY_JITTER`、`DOWNLOAD_TIMEOUT`、`RETRY_TIMES`、`AUTOTHROTTLE_*`、`DEFAULT_REQUEST_HEADERS`、`ITEM_PIPELINES`。
7. **翻页与二级页**：`yield scrapy.Request(url, callback, meta)`；`response.meta` 在回调中取上下文（页码、体裁、标题）。
