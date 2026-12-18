# 实验5 Scrapy 框架实践

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 实验内容：第7.4节 案例1 贝壳网房源信息爬取（P178）；第7.5节 案例2 古诗文网唐诗三百首爬取（P185）
- 目标站点：<http://www.bspider.top/fangke>、<http://www.bspider.top/gushiwen/ts>

## 一、实验目标

1. 理解 Scrapy 爬虫框架的项目结构（`spiders/`、`items.py`、`pipelines.py`、`settings.py`），掌握 Scrapy 项目的创建与运行流程；
2. 会编写 Spider 类：配置 `name`、`allowed_domains`、`start_urls`，在 `parse` 回调中用 `response.xpath()` 定位列表节点、循环提取结构化数据；
3. 掌握 XPath 表达式与 `.get().strip()` 清洗文本；
4. 会自定义 Item（`ShellsItem`）封装字段，并通过 Pipeline 将数据保存为 CSV；
5. 掌握 `scrapy crawl <name>` 启动命令，能定位并解决爬虫名称不匹配（`KeyError: 'Spider not found: ...'`）等加载错误；
6. 能区分【爬虫加载阶段错误】与【网页解析阶段错误】。

## 二、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 验证环境与站点：Python 3.10.8 安装 Scrapy 2.19.0；访问两个目标站，记录状态码、重定向、robots.txt 与页面结构 | 站点验证记录（见第七节） |
| 2 | 创建项目：`scrapy startproject scrapylab .`（在 `lab05/` 下），生成 `scrapy.cfg` 与 `scrapylab/` 包 | Scrapy 项目骨架 |
| 3 | 定义 Item：`items.py` 中定义 `ShellsItem(house, address, price)` 与 `TangshiItem(title, author, dynasty, category, content, translation, link)` | `scrapylab/items.py` |
| 4 | 编写爬虫：`spiders/shell.py`（`name="shell"`，列表页 + 100 页翻页）；`spiders/gushiwen.py`（`name="gushiwen"`，列表页 → 详情页两级解析） | 两个 Spider |
| 5 | 编写管道：`pipelines.py` 的 `CsvPipeline` 按 Item 类型写入 `output/fangke.csv`、`output/tangshi.csv`（UTF-8-SIG） | CSV 持久化 |
| 6 | 配置 `settings.py`：遵守 robots、限速/重试/超时、浏览器 UA、启用 Pipeline、`FANGKE_MAX_PAGES=100` | 全局配置 |
| 7 | 运行与调试：`scrapy list` 校验爬虫名；`python main.py` 或 PyCharm 运行配置依次执行两个爬虫；演示错误爬虫名 `scrapy crawl shells` 的报错 | 控制台输出、两张 CSV |
| 8 | 证据留存：真实网页、控制台运行、KeyError、CSV 数据、PyCharm 项目界面截图统一存入 `images/`，插入实验报告并提交 GitHub | 报告 + 截图 |

## 三、数据要求与验收标准

| 案例 | 数据要求 | 验收标准 | 实际结果 |
| --- | --- | --- | --- |
| 案例1 贝壳网房源 | 每个房源提取楼盘名称 `house`、楼盘地址 `address`、房价 `price`；封装为 `ShellsItem`；Pipeline 存 CSV | 爬虫类继承 `scrapy.Spider`，`name='shell'`，`scrapy crawl shell` 可运行；XPath 定位 `li.resblock-list` 循环提取；CSV 有表头且字段完整；控制台无异常 | 100 页共 **1805 条**，`output/fangke.csv`；三字段全部非空（无报价记为“价格待定”） |
| 案例2 古诗文网唐诗 | 唐诗三百首列表 + 详情页：标题、作者、朝代、体裁、正文、译文、链接；封装 `TangshiItem`；Pipeline 存 CSV | 至少 10 首唐诗具备完整的标题、作者、正文（工单验收线）；爬虫 `scrapy crawl gushiwen` 可运行；CSV 字段完整 | **320 首**全部抓取，`output/tangshi.csv`；标题/作者/正文/译文 320 首齐全，7 个体裁分组 |
| 规范要求 | 代码注释、XPath 路径标注；能区分加载阶段错误与解析阶段错误 | 源码注释完整；报告含错误演示与原因分析 | `shell.py`、`gushiwen.py` 头部均附 XPath 结构说明；报告第四节含 KeyError 截图与分析 |

## 四、项目结构

```text
lab05/
├── scrapy.cfg                    Scrapy 项目入口配置（[settings] default = scrapylab.settings）
├── main.py                       PyCharm 一键运行入口：依次执行 shell、gushiwen
├── requirements.txt              scrapy>=2.19.0
├── .idea/                        PyCharm 工程配置（解释器 C 盘 Python 3.10 + 3 个运行配置）
├── scrapylab/
│   ├── items.py                  ShellsItem / TangshiItem
│   ├── pipelines.py              CsvPipeline：按 Item 类型写 output/*.csv
│   ├── settings.py               robots / 超时 / 重试 / 自动限速 / Pipeline
│   ├── middlewares.py            脚手架默认（未改动）
│   └── spiders/
│       ├── shell.py              案例1：name="shell"，贝壳网房源 + 翻页
│       └── gushiwen.py           案例2：name="gushiwen"，唐诗列表 + 详情页
├── output/
│   ├── fangke.csv                1805 条房源（house, address, price）
│   └── tangshi.csv               320 首唐诗（7 字段）
├── images/                       报告证据截图（01~10）
├── README.md                     本文件
├── REPORT.md                     实验报告（Markdown 版）
└── 实验报告-5-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 五、运行方法

```bash
# 1. 安装依赖（使用 C 盘已有 Python 3.10：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe）
python -m pip install -r requirements.txt

# 2. 进入项目目录
cd lab05

# 3. 查看可用爬虫（应为 gushiwen、shell）
python -m scrapy list

# 4. 方式 A：一键运行两个案例
python main.py

# 5. 方式 B：按实验顺序分别运行
python -m scrapy crawl shell        # 案例1 -> output/fangke.csv
python -m scrapy crawl gushiwen     # 案例2 -> output/tangshi.csv
```

PyCharm：`File → Open` 选择 `lab05` 目录，解释器已配置为
`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`；
运行配置下拉框提供 `main (shell + gushiwen)`、`crawl shell`、`crawl gushiwen` 三项。

## 六、实验结果

| 爬虫 | 目标 | 数据量 | 输出文件 | 说明 |
| --- | --- | --- | --- | --- |
| `shell` | `http://www.bspider.top/fangke` | 1805 条 | `output/fangke.csv` | 实测有效分页 `/fangke/pg1`~`/fangke/pg100`（第 100 页 8 条，第 101 页起重复末页，故上限 100） |
| `gushiwen` | `http://www.bspider.top/gushiwen/ts` | 320 首 | `output/tangshi.csv` | 列表页 7 个体裁 320 条 → 320 个详情页；全部含正文与译文 |

唐诗体裁分布：五言律诗 80、七言律诗 53、七言绝句 51、乐府 44、五言古诗 35、五言绝句 29、七言古诗 28，合计 320 首。

## 七、站点验证、访问限制与调整记录

| 项目 | 现象 | 处理 / 调整 |
| --- | --- | --- |
| 案例1 起始地址 | `GET /fangke` → 301 `/fangke/` → 302 `/fangke/pg1` | `start_urls` 保留题目地址，`allowed_domains=['www.bspider.top']`，由 Scrapy 重定向中间件自动跟随 |
| 案例2 起始地址 | `GET /gushiwen/ts` → 301 `/gushiwen/ts/`（必须带结尾斜杠） | 同上，自动跟随重定向 |
| robots.txt | `User-agent: *` → `Allow: /` | 保持 `ROBOTSTXT_OBEY=True` |
| 站点响应 | 经 Cloudflare 代理，偶发单请求 20~30s 慢响应（探测阶段 curl 超时） | `DOWNLOAD_TIMEOUT=45`、`RETRY_TIMES=3`、`AUTOTHROTTLE_ENABLED=True`、并发 8，最终两次全量运行均 0 失败 |
| 分页结构 | “下一页”为 `javascript:;` 伪链接，分页条只渲染 pg1~pg10；首页 `data-total-count=1000` 与实际条数不一致 | 按 `/fangke/pgN` 规律构造下一页请求，`FANGKE_MAX_PAGES=100` 截止；实测 100 页 1805 条 |
| 房源名称 class | `<a class="name ">` 带尾随空格，`a[@class="name"]` 取不到 | 改为 `a[contains(@class,"name")]`，并以图片链接 `@title` 兜底 |
| 唐诗正文节点 | 详情页主正文 `id="contson"+诗文id`，页面底部另有推荐诗文的同前缀节点，直接 `//div[starts-with(@id,"contson")]` 会漏取或混入他诗 | 限定 `//div[@id="sonsyuanwen"]//div[contains(@class,"contson")][1]//text()`，320 首正文全部正确提取 |
| 爬虫名称不匹配 | `scrapy crawl shells` 报 `KeyError: 'Spider not found: shells'`（加载阶段错误，`parse` 不会执行） | `scrapy list` 核对名称，命令与 `name="shell"` 保持一致 |
| 控制台乱码 | Windows 控制台默认 GBK 显示中文日志异常 | 运行时 `chcp 65001`；CSV 用 `utf-8-sig` 便于 Excel 打开 |
| Scrapy 2.19 接口变化 | Pipeline 方法带 `spider` 参数、`RANDOMIZE_DOWNLOAD_DELAY` 产生弃用告警 | 按新接口调整签名（通过 `crawler.spider` 记录日志），改用 `DOWNLOAD_DELAY_JITTER` |

## 八、截图清单（`images/`）

| 文件 | 内容 |
| --- | --- |
| `01_fangke_page.png` | 目标站点1 贝壳网（bspider 镜像）房源列表页真实截图 |
| `02_gushiwen_page.png` | 目标站点2 古诗文网唐诗三百首列表页真实截图 |
| `03_shell_running.png` / `03_shell_done.png` | `scrapy crawl shell` 运行中逐页日志与完成后的统计（1805 条） |
| `04_fangke_csv.png` | `output/fangke.csv` 数据预览（由真实 CSV 渲染） |
| `05_keyerror_shells.png` | 错误命令 `scrapy crawl shells` 的 `KeyError: 'Spider not found: shells'` 控制台截图 |
| `06_gushiwen_running.png` / `06_gushiwen_done.png` | `scrapy crawl gushiwen` 运行中与完成统计（320 首） |
| `07_tangshi_csv.png` | `output/tangshi.csv` 数据预览（由真实 CSV 渲染） |
| `08_pycharm_project.png` | PyCharm 打开 `lab05` 项目界面 |
| `09_pycharm_code.png` | PyCharm 中 `shell.py` 源码与项目结构 |
