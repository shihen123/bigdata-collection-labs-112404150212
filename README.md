# 大数据采集与处理实验

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- GitHub 用户名：shihen123
- 仓库地址：https://github.com/shihen123/bigdata-collection-labs-112404150212

## 实验目录

| 实验 | 主题 | 入口 |
| --- | --- | --- |
| lab01 | 静态网页爬取（QQ 表情包下载 + 手机归属地查询） | [lab01/REPORT.md](lab01/REPORT.md) |
| lab02 | 网页解析（requests + BeautifulSoup 抓取大学排名、百度新闻） | [lab02/REPORT.md](lab02/REPORT.md) |
| lab03 | MySQL 数据存储1（PyMySQL 建库建表 + 豆瓣图书 40 本、安居客二手房 519 条入库） | [lab03/REPORT.md](lab03/REPORT.md) |
| lab04 | 动态网页爬取（Selenium + Edge：百度检索、软科排名翻页） | [lab04/REPORT.md](lab04/REPORT.md) |
| lab05 | Scrapy 框架实践（贝壳网房源 1805 条 + 古诗文网唐诗三百首 320 首） | [lab05/REPORT.md](lab05/REPORT.md) |
| lab06 | 数据处理（pandas 读取清洗药品销售数据 6533 条、统计、派生单价/折扣、分组排序 88 种商品） | [lab06/REPORT.md](lab06/REPORT.md) |
| lab07 | Playwright 基础操作（安装校验、页面访问、无头/有头对比、截图、上下文隔离、软科排名 2020—2026 采集） | [lab07/REPORT.md](lab07/REPORT.md) |
| lab08 | Playwright 综合实践二（元素定位、内容提取、页面交互、动态页面滚动加载与翻页采集） | [lab08/REPORT.md](lab08/REPORT.md) |
| lab11 | Playwright 综合实践三（反爬检测基线、playwright-stealth 隐身、指纹与请求头伪装、随机延时与人类行为） | [lab11/REPORT.md](lab11/REPORT.md) |
| lab12 | Playwright 综合实践四（分页翻页、无限滚动、登录态 Cookie 保存复用、带登录态采集新书列表 547 条） | [lab12/REPORT.md](lab12/REPORT.md) |

## 目录说明

```text
lab01/
├── lab1_html_api.ipynb    实验主程序（Restart Kernel → Run All 即可复现）
├── REPORT.md              实验报告（含 4 张证据截图）
├── config.py              路径、站点、超时等集中配置
├── spider_utils.py        可复用爬虫内核（请求 / 落盘 / 日志 / 脱敏）
├── run_lab01.py           命令行入口，等价于 Run All
├── data/                  devices.json（下载清单）、companies.json（归属地记录）
├── images/                4 张报告截图
├── output/                运行产物：表情包图片、mobile_query.html（不入库）
└── logs/                  运行日志（不入库）

lab02/
├── main.py                    一键运行入口，依次执行两个案例
├── spider_utils.py            通用函数：get_html() / save_csv()
├── case1_university_rank.py   案例1 中国大学排名爬取存储
├── case2_baidu_news.py        案例2 百度新闻爬取
├── requirements.txt           第三方依赖
├── output/                    school.csv（820 条排名）、baidunews.csv（38 条新闻）
├── README.md                  实验说明与关键代码
├── REPORT.md                  实验报告
└── 实验报告-2-洪英杰-112404150212.docx   实验报告（Word 版）

lab03/
├── config.py                   数据库连接（环境变量可覆盖）、目标 URL、浏览器请求头、超时/重试
├── db_utils.py                 PyMySQL 工具：连接、建库、清表、查询、控制台表格打印
├── check_db.py                 数据库状态检查：MySQL 版本、数据库列表、spider 各表记录数
├── demo_7_2_info.py            教材 7.2：创建 spider 库与 info 表，PyMySQL 新增 4 条数据并查询
├── case1_douban_books.py       案例1：豆瓣图书《新书速递》爬取 -> bookinfo（40 条）
├── case2_anjuke_houses.py      案例2：安居客重庆二手房翻页爬取 -> houseinfo（519 条）
├── main.py                     一键运行入口：check / info / douban / anjuke
├── requirements.txt            pymysql、requests、beautifulsoup4、lxml
├── .idea/                      PyCharm 工程（C 盘 Python 3.10 解释器 + 4 个运行配置）
├── images/                     报告证据截图（01~10）
├── README.md
├── REPORT.md
└── 实验报告-3-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）

lab04/
├── main.py                    一键运行两个案例
├── driver_utils.py            create_driver()：Service 指定驱动、EdgeOptions 配置、反自动化检测
├── storage.py                 save_csv()：统一写 CSV
├── case1_baidu_search.py      案例1 百度检索自动化
├── case2_shanghairanking.py   案例2 软科排名模拟鼠标翻页爬取
├── make_shots.py              把代码/数据渲染成报告用截图
├── output/                    baidu_results.csv（8 条）、shanghairanking.csv（589 条）
├── images/                    报告证据截图（01~08）
├── requirements.txt           selenium
├── README.md
├── REPORT.md
└── 实验报告-4-洪英杰-112404150212.docx   实验报告（Word 版）

lab05/
├── scrapy.cfg                  Scrapy 项目配置（settings 模块：scrapylab.settings）
├── main.py                     PyCharm 一键运行入口：依次执行 shell、gushiwen
├── requirements.txt            scrapy>=2.19.0
├── .idea/                      PyCharm 工程（C 盘 Python 3.10 解释器 + 3 个运行配置）
├── scrapylab/
│   ├── items.py                ShellsItem(house, address, price)、TangshiItem(7 字段)
│   ├── pipelines.py            CsvPipeline：按 Item 类型写 output/*.csv
│   ├── settings.py             robots / 超时 / 重试 / 自动限速 / Pipeline
│   └── spiders/
│       ├── shell.py            案例1 贝壳网房源（name="shell"，100 页翻页）
│       └── gushiwen.py         案例2 古诗文网唐诗三百首（name="gushiwen"，列表+详情页）
├── output/                     fangke.csv（1805 条）、tangshi.csv（320 首）
├── images/                     真实截图与数据预览（01~09）
├── README.md                   实验目标/步骤/数据要求/验收标准/站点验证记录
├── REPORT.md                   实验报告（Markdown 版）
└── 实验报告-5-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）

lab06/
├── config.py                  路径、列名与输出目录常量（DATA_PATH / OUTPUT_DIR）
├── data_loader.py             load_raw_data() / load_clean_data() 读取与去空值公共函数
├── req1_read_clean.py         要求1：read_csv + dropna + loc/iloc 打印第一笔记录
├── req2_receipt_stats.py      要求2：实收金额 max/min/mean/sum/var
├── req3_price_discount.py     要求3：apply()+lambda 新增“单价”“折扣”两列
├── req4_group_sort.py         要求4：groupby()+sort_values() 商品总销量降序排名
├── main.py                    一键运行入口：依次执行要求1~4
├── make_shots.py              由真实输出 CSV 渲染排名表与文件清单数据预览图
├── requirements.txt           pandas>=2.0.0、numpy>=1.24.0
├── .idea/                     PyCharm 工程（C 盘 Python 3.10 解释器 + 5 个运行配置）
├── data/药品销售数据.csv        原始数据（6536 条 × 7 列，含空值）
├── output/                    清洗后数据.csv（6533 条）、实收金额统计.csv、
│                              销售明细_含单价折扣.csv（6533×9）、商品总销量排名.csv（88 种）、run_*.txt
├── images/                    报告证据截图（PyCharm 界面/代码/运行结果/数据预览，01~12）
├── README.md                  实验目标/步骤/数据要求/验收标准/结果
├── REPORT.md                  实验报告（Markdown 版）
└── 实验报告-6-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图与表格）

lab07/
├── config.py                  路径、URL、超时、内核目录与期望值集中配置
├── browser_utils.py           launch_browser() / new_context() / capture_log() 公共函数
├── task1_install_check.py     任务1：版本、内核目录、playwright install --list 与可执行文件校验
├── task2_visit_page.py        任务2：有头模式启动 Chromium 访问百度，输出标题与 URL
├── task3_headless_compare.py  任务3：无头/有头模式各运行一次并计时对比
├── task4_screenshot_info.py   任务4：页面信息、整页截图、选择器探测与元素截图
├── task5_context_isolation.py 任务5：两个 BrowserContext 的 Cookie 隔离验证
├── task6_shanghairanking.py   任务6：软科 2020—2026 排名采集（等待 table + tbody 行）
├── main.py                    一键运行入口：依次执行任务1~6
├── make_shots.py              由真实源码/日志/CSV 渲染报告截图
├── requirements.txt           playwright>=1.66.0、Pillow>=10.0.0
├── .idea/                     PyCharm 工程（C 盘 Python 3.10 + 8 个运行配置）
├── output/                    软科排名 CSV（2026 前10 / 2026 首页30 / 2020—2026 各年前10）、
│                              task3_compare.csv、task5_cookies.csv、task4_page_info.txt、run_*.txt
├── images/                    18 张截图（01~18：终端输出、代码、真实页面/元素截图、数据表）
├── README.md                  实验目标/环境/步骤/验收结果/运行方式/截图清单
├── REPORT.md                  实验报告（Markdown 版）
└── 实验报告-7-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图与表格）

lab08/
├── config.py / browser_utils.py   全局配置、日志落盘、CSV 保存
├── form_demo.html                 任务三本地表单页（输入/下拉/复选/提交）
├── task1_locators.py              任务1：四种 Locator 定位与 count() 验证
├── task2_extract.py               任务2：文本 / 属性 / 批量内容提取
├── task3_form_interact.py         任务3：输入 / 下拉 / 勾选 / 悬停 / 提交
├── task4_dynamic_scrape.py        任务4：图片滚动加载 + 电影站翻页增量爬取
├── main.py / make_shots.py / requirements.txt
├── output/                        movies.csv（100 条）、task1~task4 结果 CSV、run_*.txt
├── images/                        17 张截图（01~17）
├── README.md / REPORT.md
└── 实验报告-8-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）

lab11/
├── config.py                      检测站地址、用户代理/视口/屏幕/语言/时区/请求头
├── browser_utils.py               检测表解析 parse_bot_tables()、bot_info()、bot_session()、save_csv()
├── task1_baseline.py              任务1：未隐身基线（webdriver=True，主表 10/11）
├── task2_stealth.py               任务2：playwright-stealth 2.x 隐身前后对比（11/0）
├── task3_fingerprint.py           任务3：手动指纹 + 请求头 + 原型层 webdriver 覆盖（10/10 检查）
├── task4_human_behavior.py        任务4：随机延时/人类行为 + 综合隐身 + 名言提取
├── main.py / make_shots.py / requirements.txt
├── output/                        task1~task4 检测 CSV、task4_quotes.csv、run_*.txt
├── images/                        17 张截图（01~17）
├── README.md / REPORT.md
└── 实验报告-11-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）

lab12/
├── config.py                      站点、超时、演示账号（环境变量可覆盖）、STATE_FILE 路径
├── browser_utils.py               日志落盘、浏览器/上下文、save_csv()
├── task1_pagination_quotes.py     任务1：点击 Next 与 /page/N/ 两种翻页
├── task2_infinite_scroll.py       任务2：滚动加载 + 高度判据 + 去重
├── task3_login_cookie.py          任务3：登录保存、复用验证、无 Cookie 对照
├── task4_books_crawler.py         任务4：Stealth + 登录态 + 分页采集新书列表（55 页 547 条）
├── main.py / make_shots.py / requirements.txt
├── output/                        books.csv（547×13）、quotes_*.csv、task1~task4 CSV、run_*.txt
│                                  login_state.json 为敏感登录态，已 .gitignore 不入库
├── images/                        16 张截图（01~16）
├── README.md / REPORT.md
└── 实验报告-12-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 运行方式

### lab01

```bash
# 1. 安装依赖（使用仓库所在项目的虚拟环境）
python -m pip install requests jupyterlab nbconvert ipykernel
python -m ipykernel install --user --name lab01 --display-name "Python (lab01)"

# 2. 配置被测手机号（不入库，二选一）
#    方式 A：环境变量  LAB01_PHONE
#    方式 B：把号码写入 lab01/.phone.local

# 3. 运行
python lab01/run_lab01.py --task all
```

也可直接用 PyCharm / JupyterLab 打开 `lab01/lab1_html_api.ipynb`，选择内核 `Python (lab01)` 后
`Restart Kernel and Run All`。

### lab02

```bash
# 1. 安装依赖
pip install -r lab02/requirements.txt

# 2. 运行（也可分别运行 case1_university_rank.py / case2_baidu_news.py）
python lab02/main.py
```

PyCharm 中打开 `lab02` 目录即可，解释器已配置为 C 盘 Python 3.10
（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`）。
运行后生成 `lab02/output/school.csv`（820 条高校排名）与 `lab02/output/baidunews.csv`（38 条新闻）。

### lab03

```bash
# 前置：本地 MySQL 服务已启动（MySQL80），root 密码可写入环境变量 LAB3_DB_PASSWORD（默认 123456）
# 1. 安装依赖（C 盘 Python 3.10）
python -m pip install -r lab03/requirements.txt

# 2. 运行：状态检查 -> 7.2 info 表演示 -> 案例1 豆瓣图书 -> 案例2 安居客二手房
cd lab03
python main.py

# 或分步执行
python check_db.py                # 查看 MySQL/PyMySQL 连接与 spider 库表记录数
python demo_7_2_info.py           # 教材 7.2：建库 spider、建表 info、PyMySQL 新增 4 条数据
python case1_douban_books.py      # 案例1：豆瓣图书 40 本 -> spider.bookinfo
python case2_anjuke_houses.py     # 案例2：安居客二手房 519 条 -> spider.houseinfo
```

PyCharm 中打开 `lab03` 目录即可，解释器为 C 盘 Python 3.10，运行配置提供 `main (all)`、
`demo_7_2_info`、`case1_douban`、`case2_anjuke`。数据库 `spider` 中 `info` 4 条、`bookinfo` 40 条、
`houseinfo` 519 条；截图与说明见 [lab03/README.md](lab03/README.md)、[lab03/REPORT.md](lab03/REPORT.md)。

### lab04

```bash
# 1. 安装依赖
pip install -r lab04/requirements.txt

# 2. 运行（也可分别运行 case1_baidu_search.py / case2_shanghairanking.py）
python lab04/main.py
```

依赖条件：Edge 浏览器 158.0.4370.45 + 同版本 `msedgedriver.exe`（路径 `D:/msedgedriver64/`，
可用环境变量 `MSEDGEDRIVER` 覆盖）。两个案例都会启动**有界面**的 Edge，可以观察自动化过程。
运行后生成 `lab04/output/baidu_results.csv`（8 条检索结果）与 `lab04/output/shanghairanking.csv`
（589 所高校，翻 20 页），截图写入 `lab04/images/`。

### lab05

```bash
# 1. 安装依赖（使用 C 盘已有 Python 3.10：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe）
python -m pip install -r lab05/requirements.txt

# 2. 进入项目目录并确认爬虫名称
cd lab05
python -m scrapy list            # gushiwen / shell

# 3. 一键运行两个案例（按实验顺序：案例1 贝壳网 -> 案例2 古诗文网唐诗三百首）
python main.py

# 或分别运行
python -m scrapy crawl shell      # -> output/fangke.csv（100 页，1805 条）
python -m scrapy crawl gushiwen   # -> output/tangshi.csv（320 首）
```

PyCharm 中打开 `lab05` 目录即可，解释器已配置为 C 盘 Python 3.10；
运行配置已提供 `main (shell + gushiwen)`、`crawl shell`、`crawl gushiwen`。
截图与报告说明见 [lab05/README.md](lab05/README.md)、[lab05/REPORT.md](lab05/REPORT.md)。

### lab06

```bash
# 使用 C 盘已有 Python 3.10.8：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe
cd lab06
python main.py                   # 一键运行要求1~4

# 也可单独运行
python req1_read_clean.py        # -> output/清洗后数据.csv（6533 条）
python req2_receipt_stats.py     # -> output/实收金额统计.csv（5 项统计）
python req3_price_discount.py    # -> output/销售明细_含单价折扣.csv（6533×9）
python req4_group_sort.py        # -> output/商品总销量排名.csv（88 种商品）
python make_shots.py             # 可选：重新渲染 Top15 排名表与输出清单数据预览图
```

PyCharm 中打开 `lab06` 目录即可，解释器已配置为 C 盘 Python 3.10.8；
运行配置已提供 `main (全部要求)`、`req1 (要求1 读取与清洗)`、`req2 (要求2 实收金额统计)`、
`req3 (要求3 单价与折扣)`、`req4 (要求4 分组排序)`。
结果摘要：清洗后 6533 条；实收金额最大值 2650.00、最小值 0.03、均值 46.7579、和 305469.17、方差 6548.2924；
新增“单价”“折扣”两列；88 种商品总销量 15663，前 3 名为苯磺酸氨氯地平片(安内真) 1773、
开博通 1456、酒石酸美托洛尔片(倍他乐克) 1122。
截图与报告说明见 [lab06/README.md](lab06/README.md)、[lab06/REPORT.md](lab06/REPORT.md)。

### lab07

```bash
# 使用 C 盘已有 Python 3.10.8：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe
python -m pip install -r lab07/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 首次运行需下载 Chromium 内核到 D:\ms-playwright（PowerShell 中设置以下两个环境变量）
#   PLAYWRIGHT_BROWSERS_PATH   = D:\ms-playwright
#   PLAYWRIGHT_DOWNLOAD_HOST   = https://npmmirror.com/mirrors/playwright
python -m playwright install chromium

cd lab07
python main.py                   # 一键运行任务1~6（约 40 秒；任务2、3 会短暂弹出浏览器窗口）
python make_shots.py             # 可选：由真实日志/CSV 重新生成报告截图

# 也可单独运行
python task1_install_check.py    # 版本与内核校验
python task2_visit_page.py       # 有头模式访问百度 -> images/04_task2_baidu_page.png
python task3_headless_compare.py # 无头/有头对比 -> output/task3_compare.csv
python task4_screenshot_info.py  # 整页/元素截图 -> images/08_baidu_full.png、09_baidu_search_btn.png
python task5_context_isolation.py  # 上下文隔离 -> output/task5_cookies.csv
python task6_shanghairanking.py  # 软科 2020—2026 -> output/shanghairanking_*.csv
```

PyCharm 中打开 `lab07` 目录即可，解释器已配置为 C 盘 Python 3.10.8；运行配置已提供
`main (全部任务)`、`task1`~`task6` 与 `make_shots`。
结果摘要：playwright 1.66.1 / Chromium 161.0.8219.4；百度首页标题“百度一下，你就知道”；
无头 1.18 s、有头 1.39 s；整页截图 1280×768、搜索按钮元素截图 108×44；ctx1 有 user=zhangsan、ctx2 无；
软科 2026 主榜前 10 名与指导书表4 10/10 一致，2020—2026 共采集 70 条（各年前 10）。
截图与报告说明见 [lab07/README.md](lab07/README.md)、[lab07/REPORT.md](lab07/REPORT.md)。

### lab08

```bash
# 使用 C 盘已有 Python 3.10.8：C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe
python -m pip install -r lab08/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
cd lab08
python main.py                   # 一键运行任务1~4（任务3 使用本地 form_demo.html）
python make_shots.py             # 可选：由真实日志/CSV 重新生成报告截图
```

结果摘要：四种定位命中 1/1/1/71（CSS/XPath/语义化/批量）；按钮文本「百度一下」、导航 21 条、链接 69 条；
本地表单提交成功（用户名 zhangsan、城市上海 value=shanghai、协议勾选）；百度图片滚动有效大图 45→90→124→172 张；
电影列表站 10 页 100 条（0 重复、9 列）保存 `movies.csv`。
截图与报告说明见 [lab08/README.md](lab08/README.md)、[lab08/REPORT.md](lab08/REPORT.md)。

### lab11

```bash
# 使用 C 盘已有 Python 3.10.8
python -m pip install -r lab11/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
cd lab11
python main.py                   # 一键运行任务1~4（约 1~2 分钟；部分任务为有头模式）
python make_shots.py             # 可选：由真实日志/CSV 重新生成报告截图
```

结果摘要：未隐身基线 `navigator.webdriver=True`，主检测表 10/11（WebDriver (New) 失败）；Stealth 隐身（playwright-stealth 2.0.3）后 11/0、指纹扫描 20/0；
手动指纹 10 项一致性检查全通过（`webdriver=False` 且 `hasOwnProperty=False`、UA Chrome/161、1920×1080、zh-CN、Asia/Shanghai）；
综合隐身（`webgl_vendor=False`、`chrome_runtime=True` + 行为模拟）主表 11/0、扫描 20/0，提取名言 10 条，`human_type` 输入「大数据采集」。
截图与报告说明见 [lab11/README.md](lab11/README.md)、[lab11/REPORT.md](lab11/REPORT.md)。

### lab12

```bash
# 使用 C 盘已有 Python 3.10.8
python -m pip install -r lab12/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
# 教学平台演示账号可通过环境变量 LAB12_USER / LAB12_PASS 覆盖
cd lab12
python main.py                   # 一键运行任务1~4（任务3 为有头登录，任务4 复用登录态）
python make_shots.py             # 可选：由真实日志/CSV 重新生成报告截图
```

结果摘要：两种翻页方式各 10 页 100 条且集合一致；无限滚动 11 轮（最终高度 15911px）去重后 100 条；
登录态保存/复用/无 Cookie 对照三阶段验证通过；带登录态动态读取 55 页，采集新书 547 条 × 13 列保存 `books.csv`（去重后 547 条，评分缺失 282、出版年月缺失 227、价格缺失 46）。
`output/login_state.json` 为敏感登录态，已写入 `.gitignore` 不入库。
截图与报告说明见 [lab12/README.md](lab12/README.md)、[lab12/REPORT.md](lab12/REPORT.md)。
