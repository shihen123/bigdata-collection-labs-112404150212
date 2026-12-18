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
| lab04 | 动态网页爬取（Selenium + Edge：百度检索、软科排名翻页） | [lab04/REPORT.md](lab04/REPORT.md) |
| lab05 | Scrapy 框架实践（贝壳网房源 1805 条 + 古诗文网唐诗三百首 320 首） | [lab05/REPORT.md](lab05/REPORT.md) |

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
