# 实验2 网页解析

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班

## 一、实验目的与要求

### 1. 目的

掌握使用 `requests` 库发送网络请求获取网页 HTML 源码，利用 `BeautifulSoup` 完成 HTML 网页解析；学会通过 CSS 选择器提取网页表格中的结构化高校排名数据，理解网页爬取与数据提取的基本流程，实现网页数据的读取与解析。

### 2. 要求

1. 使用 `requests` 完成目标网页请求，设置编码处理，捕获网络访问异常；
2. 使用 `BeautifulSoup`（lxml 解析器）解析网页文档，运用 CSS 选择器定位表格行、单元格。

## 二、实验平台与环境

1. 开发语言：Python 3.10.8
2. 调用的包：`requests`、`bs4`（BeautifulSoup）、`csv`、`lxml` 解析器
3. 调试和运行环境：本地 PC，Windows 操作系统；PyCharm 代码编辑器，解释器使用 C 盘 Python（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`）

## 三、项目结构

```
lab02/
├── main.py                    # 一键运行入口，依次执行两个案例
├── spider_utils.py            # 通用函数：get_html() / save_csv()
├── case1_university_rank.py   # 案例1 中国大学排名爬取存储
├── case2_baidu_news.py        # 案例2 百度新闻爬取
├── requirements.txt           # 第三方依赖
├── output/                    # 抓取结果
│   ├── school.csv             # 案例1 结果
│   └── baidunews.csv          # 案例2 结果
├── README.md
└── REPORT.md
```

爬虫程序的三个步骤被拆成三部分：**网页数据获取**（`get_html`）、**网页解析**（各案例的 `parser`）、**数据存储**（`save_csv`）。两个案例共用获取与存储函数，案例代码只需要专注解析逻辑，这与教材 4.3.2 节"读者编写爬虫程序中只需要关注解析函数的编写"的思路一致。

## 四、运行方法

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 运行全部案例（也可分别运行 case1_university_rank.py / case2_baidu_news.py）
python main.py
```

PyCharm 中直接右键 `main.py` → Run 即可，解释器已在 `.idea/misc.xml` 中配置为 C 盘 Python 3.10。

## 五、实验结果

### 案例1 中国大学排名爬取存储

目标：<http://www.bspider.top/gaosan/>，结果文件 `output/school.csv`。

| 项目 | 结果 |
| --- | --- |
| CSS 选择器 | `table>tbody>tr` 外层定位数据行，`row.select("td")` 二次查找单元格 |
| 匹配行数 | 821 行（含 1 行表头，有效数据 820 条） |
| 输出字段 | 学校名称、总分、全国排名、星级排名、办学层次 |
| 编码 | `utf-8-sig`，Excel 打开不乱码 |

`output/school.csv` 前几行：

```csv
学校名称,总分,全国排名,星级排名,办学层次
北京大学,100,1,8★,世界一流大学
清华大学,99.81,2,8★,世界一流大学
浙江大学,80.72,4,8★,世界一流大学
```

### 案例2 百度新闻爬取

目标：<http://www.bspider.top/baidunews/>，结果文件 `output/baidunews.csv`。

| 项目 | 结果 |
| --- | --- |
| 热点新闻选择器 | `div#pane-news div.hotnews li` |
| 焦点新闻选择器 | `div#pane-news ul.focuslistnews > li` |
| 抓取条数 | 38 条（热点新闻 8 条、焦点新闻 30 条） |
| 输出字段 | 新闻类型、新闻标题、新闻链接 |

`output/baidunews.csv` 前几行：

```csv
新闻类型,新闻标题,新闻链接
热点新闻,焦点访谈：领航命运与共勇担当,https://news.cctv.com/2021/08/06/ARTIaTlQy24X3APMpJq1zp1N210806.shtml
热点新闻,“CGTN就彭博社全球抗疫排名回应”引关注,#
焦点新闻,王者之师！中国乒乓球男团夺冠,http://baijiahao.baidu.com/s?id=1707348509376515685
```

> 说明：页面是静态教学快照，部分标题的 `href` 为 `#`，属于原网页本身的数据，程序按实际值保存。

## 六、关键代码说明

### 1. GET 请求通用函数（捕获异常 + 编码处理）

```python
def get_html(url, timeout=DEFAULT_TIMEOUT, headers=None, retries=3):
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, timeout=timeout, headers=headers or DEFAULT_HEADERS)
            r.encoding = r.apparent_encoding   # 用返回内容推断编码，避免中文乱码
            r.raise_for_status()               # 状态码不是 200 时抛出 HTTPError
            return r.text
        except requests.exceptions.RequestException as error:
            print(f"[请求失败 {attempt}/{retries}] {url} -> {error}", file=sys.stderr)
    return None
```

`r.encoding = r.apparent_encoding` 解决中文乱码；`raise_for_status()` 把 4xx/5xx 变成异常；`except` 统一捕获 `RequestException`，网络异常不会让程序崩溃。

### 2. 表格解析（二次查找）

```python
for row in soup.select("table>tbody>tr"):     # 外层：821 个数据行
    td_html = row.select("td")                # 二次查找：取该行的单元格
    if td_html[0].text.strip() == "名次":      # 跳过表头行
        continue
    row_data = [td_html[1].text.strip(), ...]
```

先定位行、再定位单元格，避免一次性写复杂选择器，代码更好维护。

### 3. 新闻解析（多块结构分别定位）

```python
hot_items = soup.select("div#pane-news div.hotnews li")
focus_items = soup.select("div#pane-news ul.focuslistnews > li")
```

页面各 TAB 面板里都有同名的 `ul.focuslistnews`，若不加 `#pane-news` 限定会抓到 100 多条重复数据；限定在激活面板内只取首页默认展示的新闻。

## 七、遇到的问题与解决

| 问题 | 原因 | 解决方法 |
| --- | --- | --- |
| CSV 中文乱码 | Windows 下 Excel 默认按 GBK 解析 | 写入时使用 `encoding="utf-8-sig"` |
| CSV 每行之间多空行 | Windows 下 `\n` 被转成 `\r\n` 与 csv 模块自身换行重复 | `open(..., newline="")` |
| 目标站点偶发 Read timeout | 教学站点响应不稳定 | `timeout` 加长并加入 3 次重试 |
| 表头被当成数据写入 | 表头行也在 `tbody` 中 | 判断首列为"名次"时跳过 |
| 焦点新闻抓到 122 条 | 各 TAB 面板都有 `ul.focuslistnews` | 用 `div#pane-news` 限定范围 |

## 八、本次实验用到的重要知识点

1. `requests.get()` 发送 GET 请求，`timeout` 设置超时，`raise_for_status()` 检查状态码；
2. `r.encoding = r.apparent_encoding` 处理中文网页编码；
3. `BeautifulSoup(html, "lxml")` 用 lxml 解析器构建 soup 对象；
4. CSS 选择器：后代选择器（空格）、子元素选择器（`>`）、类选择器（`.hotnews`）、id 选择器（`#pane-news`）、属性组合；
5. 二次查找：先 `select` 定位行，再在行对象上 `select` 定位单元格；
6. `.text.strip()` 取标签文本并去除空白；
7. `csv.writer` 写入 CSV，`newline=""` 与 `utf-8-sig` 两个细节；
8. 异常捕获与失败重试，让爬虫在不可靠网络下依然稳定。
