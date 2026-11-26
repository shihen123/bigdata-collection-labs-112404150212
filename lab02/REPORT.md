# 实验2 网页解析 —— 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班

---

## 一、实验目的与要求

**目的**：掌握使用 requests 库发送网络请求获取网页 HTML 源码，利用 BeautifulSoup 完成 HTML 网页解析；学会通过 CSS 选择器提取网页表格中的结构化高校排名数据，理解网页爬取与数据提取的基本流程，实现网页数据的读取与解析。

**要求**：

1. 使用 requests 完成目标网页请求，设置编码处理，捕获网络访问异常；
2. 使用 BeautifulSoup（lxml 解析器）解析网页文档，运用 CSS 选择器定位表格行、单元格。

## 二、实验平台与环境

1. 开发语言：Python 3.10.8
2. 调用的包：requests、bs4（BeautifulSoup）、csv、lxml 解析器
3. 调试和运行环境：本地 PC，Windows 操作系统；PyCharm 代码编辑器；解释器使用 C 盘 Python（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`）

## 三、实验内容与完成情况

### 案例1 中国大学排名爬取存储（4.2 节 P73）

目标网址：<http://www.bspider.top/gaosan/>

**（1）页面分析。** 用 Chrome 打开目标页，按 F12 打开开发者工具，用 `Ctrl+Shift+C` 选取任意一行排名信息，发现排名表用 `<table>` 布局：表头行 `tr` 的 class 为 `firstRow`，全部数据行都在 `tbody` 下，每行 6 个 `td`（名次、学校名称、总分、全国排名、星级排名、办学层次）。在 Elements 面板按 `Ctrl+F` 输入选择器 `table>tbody>tr`，匹配结果为 821 行，与网页显示的 821 所高校一致，确认外层选择器可用。

**（2）完成情况。** 按"网页获取 → 网页解析 → 数据存储"三步实现，代码见 `case1_university_rank.py`，结果文件 `output/school.csv`。

- 外层用 `soup.select("table>tbody>tr")` 一次取出全部数据行；
- 在每行对象上 `row.select("td")` 做二次查找，按下标 1~5 取五列文本；
- 判断首列为"名次"时跳过表头行，避免表头被当成一条数据；
- 共解析 **820 条**有效数据（821 行减去 1 行表头），写入 `output/school.csv`。

结果示例：

| 学校名称 | 总分 | 全国排名 | 星级排名 | 办学层次 |
| --- | --- | --- | --- | --- |
| 北京大学 | 100 | 1 | 8★ | 世界一流大学 |
| 清华大学 | 99.81 | 2 | 8★ | 世界一流大学 |
| 浙江大学 | 80.72 | 4 | 8★ | 世界一流大学 |

### 案例2 百度新闻爬取（4.3 节 P77）

目标网址：<http://www.bspider.top/baidunews/>

**（1）页面分析。** 首页"热点要闻"的 HTML 结构分两块：热点新闻被 class 为 `hotnews` 的 div 包裹（`div.hotnews > ul > li > strong > a`），焦点新闻被 class 为 `focuslistnews` 的 ul 包裹（`ul.focuslistnews > li > a`）。进一步观察发现页面上还有国内、国际、军事、财经等多个 TAB，每个 TAB 面板里都有一份 `ul.focuslistnews`，直接使用该类名会匹配到 122 条、大量重复，因此把选择器限定在当前激活面板 `div#pane-news` 之内。

**（2）完成情况。** 代码见 `case2_baidu_news.py`，结果文件 `output/baidunews.csv`。

- 热点新闻：`div#pane-news div.hotnews li`，遍历其中每个 `a` 取标题与 href；
- 焦点新闻：`div#pane-news ul.focuslistnews > li`，同样取每个 `a`；
- 用正则 `\s+` 去掉源码标题里的换行与缩进，并过滤"专题""图集"等附属链接；
- 共解析 **38 条**新闻（热点新闻 8 条、焦点新闻 30 条），写入 `output/baidunews.csv`。

结果示例：

| 新闻类型 | 新闻标题 | 新闻链接 |
| --- | --- | --- |
| 热点新闻 | 焦点访谈：领航命运与共勇担当 | https://news.cctv.com/2021/08/06/ARTIaTlQy24X3APMpJq1zp1N210806.shtml |
| 焦点新闻 | 王者之师！中国乒乓球男团夺冠 | http://baijiahao.baidu.com/s?id=1707348509376515685 |

> 页面为静态教学快照，部分标题 href 为 `#`，属于原网页数据，程序按实际值保存。

### 通用函数抽取

两个案例的获取与存储逻辑完全相同，抽成 `spider_utils.py`：

- `get_html(url, timeout, headers, retries)`：GET 请求 + 编码处理 + 异常捕获 + 失败重试，失败返回 `None`；
- `save_csv(rows, path, header)`：`csv.writer` 一次性写入，`newline=""` 防空行，`utf-8-sig` 防乱码。

## 四、遇到的问题和解决方法

1. **CSV 用 Excel 打开中文乱码。** 原因是 Excel 默认按 GBK 解码 CSV，解决方法是写入时指定 `encoding="utf-8-sig"`，带 BOM 的 UTF-8 Excel 可正确识别。
2. **CSV 每两行之间多出一行空行。** 原因是 Windows 下 `open()` 会把 `\n` 转成 `\r\n`，与 csv 模块自己写的换行叠加，解决方法是在 `open()` 中加 `newline=""`。
3. **请求偶发 `ReadTimeout`。** 教学站点响应不稳定，解决方法是将 `timeout` 放宽到 20 秒，并加入最多 3 次失败重试。
4. **表头被当成数据行写入。** 表头行同样在 `tbody` 内、也匹配 `table>tbody>tr`，解决方法是判断首列文本为"名次"时 `continue` 跳过。
5. **焦点新闻抓到 122 条重复数据。** 原因是各 TAB 面板都有 `ul.focuslistnews`，解决方法是用 `div#pane-news` 把范围限定在首页激活面板内。

## 五、未解决的问题

无。

## 六、本次实验用到的重要知识点或代码

**（1）GET 请求通用函数**

```python
def get_html(url, timeout=DEFAULT_TIMEOUT, headers=None, retries=3):
    for attempt in range(1, retries + 1):
        try:
            r = requests.get(url, timeout=timeout, headers=headers or DEFAULT_HEADERS)
            r.encoding = r.apparent_encoding   # 设置返回内容的字符编码
            r.raise_for_status()               # 状态码不等于 200 抛出异常
            return r.text                      # 返回网页文本内容
        except requests.exceptions.RequestException as error:
            print(f"[请求失败 {attempt}/{retries}] {url} -> {error}", file=sys.stderr)
    return None
```

**（2）表格解析（二次查找）**

```python
soup = BeautifulSoup(html, "lxml")
out_list = []
for row in soup.select("table>tbody>tr"):
    td_html = row.select("td")
    if td_html[0].text.strip() == "名次":
        continue
    row_data = [
        td_html[1].text.strip(),   # 学校名称
        td_html[2].text.strip(),   # 总分
        td_html[3].text.strip(),   # 全国排名
        td_html[4].text.strip(),   # 星级排名
        td_html[5].text.strip(),   # 办学层次
    ]
    out_list.append(row_data)
```

**（3）新闻解析（限定面板范围）**

```python
hot_items = soup.select("div#pane-news div.hotnews li")
focus_items = soup.select("div#pane-news ul.focuslistnews > li")
```

**（4）CSV 存储**

```python
with open(path, "w", newline="", encoding="utf-8-sig") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)
```

知识点小结：requests 超时与异常处理、`apparent_encoding` 编码推断、BeautifulSoup + lxml 解析、CSS 选择器的后代 / 子元素 / 类 / id 选择器、二次查找思路、`text.strip()` 取文本、csv 写入的两个格式细节（`newline=""`、`utf-8-sig`）。
