# 实验8 Playwright 综合实践二：元素定位、交互与动态数据抓取 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验项目：实践8 Playwright 综合实践二——元素定位、交互与动态数据抓取
- 实验时间：2026 年 12 月 25 日

## 一、实验目的与要求

### 1. 实验目的

本次实验在实践7 掌握 Playwright 基础操作的基础上，进一步学习 Playwright 的四种元素定位方式（CSS 选择器、XPath、语义化定位、多元素批量定位），熟练掌握文本、属性、批量数据的提取方法；掌握输入、点击、悬停、下拉、复选框等页面交互操作与表单提交；掌握动态 JS 页面的加载等待、滚动加载、增量爬取与数据保存为 CSV 文件的方法，并区分各类等待策略的适用场景，熟练运用 Playwright 自动等待机制，为后续真实网页数据的采集与处理打下基础。

### 2. 实验内容和要求

1. 任务一：Locator 定位器专项练习（20 分钟）——掌握 CSS 选择器、XPath、语义化定位、多元素批量定位四种元素定位方式；
2. 任务二：内容提取专项练习（15 分钟）——掌握文本、属性、批量数据的提取方法；
3. 任务三：页面交互操作练习（15 分钟）——掌握输入、点击、悬停、下拉、复选框等页面交互操作与表单提交；
4. 任务四：动态 JS 渲染页面爬取 + CSV 保存（40 分钟）——掌握动态页面加载等待、滚动加载、增量爬取与数据保存为 CSV 文件。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 调用的包 | playwright 1.66.1（`sync_playwright` 同步 API）、csv（标准库）、Pillow 12.2.0（渲染日志/数据表截图）；`requirements.txt`：playwright>=1.66.0、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4（`playwright install chromium` 下载到 `D:\ms-playwright`）；`config.py` 导入时统一设置 `PLAYWRIGHT_BROWSERS_PATH` |
| 调试和运行环境 | PyCharm 2026.2.3（`lab08/` 工程）；命令行使用 C 盘 Python 3.10.8；本地测试页 `lab08/form_demo.html` |
| 输出与截图 | `lab08/output/`（movies.csv 等 10 个 CSV 与运行日志）；`lab08/images/`（17 张截图，编号 01~17 与图1~图17 对应） |

## 三、实验内容与完成情况

本实验在 `lab08/` 目录下搭建工程：`config.py` 集中管理路径、站点地址、超时与内核目录；`browser_utils.py` 封装日志落盘 `capture_log()`、浏览器/上下文创建与 `save_csv()`；`form_demo.html` 为任务三的本地交互表单页；4 个任务各自对应一个可独立运行的脚本，`main.py` 依次调用 `run()` 完成一键运行，`make_shots.py` 基于真实源码、日志与 CSV 生成报告截图。

```text
lab08/
├── config.py / browser_utils.py       全局配置、日志落盘、CSV 保存
├── form_demo.html                     任务三本地表单测试页（输入/下拉/复选/提交）
├── task1_locators.py                  任务1：四种 Locator 定位与 count() 验证
├── task2_extract.py                   任务2：文本 / 属性 / 批量内容提取
├── task3_form_interact.py             任务3：输入 / 下拉 / 勾选 / 悬停 / 提交
├── task4_dynamic_scrape.py            任务4：图片滚动加载 + 电影站翻页增量爬取
├── main.py / make_shots.py / requirements.txt
├── output/                            movies.csv 等结果文件与运行日志
├── images/                            17 张截图（编号 01~17）
├── README.md / REPORT.md
└── 实验报告-8-洪英杰-112404150212.docx
```

### 1. 任务1：Locator 定位器专项练习

以百度首页为练习页面，分别用四种方式定位元素，并统一用 `count()` 验证命中数量：CSS 选择器优先选择有稳定 id 的 `#kw`；XPath 用 `xpath=//*[@id='kw']` 定位同一输入框；语义化定位用 `get_by_role("button", name="百度一下")` 按角色与可访问名称匹配搜索按钮；批量定位用 `locator("a")` 一次拿到页面全部链接。

**关键代码**（完整代码见 `lab08/task1_locators.py`）：

```python
kw_css = page.locator("#kw")
print("CSS 命中：", kw_css.count())
kw_xpath = page.locator("xpath=//*[@id='kw']")
print("XPath 命中：", kw_xpath.count())
btn = page.get_by_role("button", name="百度一下")
print("语义化命中：", btn.count())
links = page.locator("a")
print("批量命中：", links.count())
print("前 5 个文本：", links.all_text_contents()[:5])
```

**运行结果**（`output/run_task1.txt`、`output/task1_locators.csv`）：

- 页面标题为「百度一下，你就知道」；
- CSS、XPath、语义化三种方式各命中 **1** 个，批量定位 `a` 标签命中 **71** 个，前 5 个链接文本为「新闻、hao123、地图、贴吧、视频」；
- 顺带探测历史选择器：`#su` 与 `#chat-submit-button` 的 `count()` 均为 0，`#ci-submit-button` 为 1，说明页面改版后旧选择器已失效，使用 `count()` 做第一道检查十分必要。

| 定位方式 | 写法示例 | `count()` 命中数量 | 适用场合 |
| --- | --- | ---: | --- |
| CSS 选择器 | `#kw` | 1 | 有稳定 id 的输入框，速度快、语法简洁 |
| XPath | `xpath=//*[@id='kw']` | 1 | 与 CSS 定位同一元素，适合复杂层级/属性组合 |
| 语义化定位 | `get_by_role('button', name='百度一下')` | 1 | 按钮、链接、表单标签等语义稳定元素 |
| 批量定位 | `locator('a')` | 71 | 一次拿到全部 a 链接，按文档顺序返回 |

![图1 任务1 核心代码 task1_locators.run()](images/01_task1_code.png)

![图2 任务1 运行输出：四种定位方式命中数量](images/02_task1_result.png)

![图3 任务1 百度首页页面截图](images/03_task1_baidu_page.png)

**完成情况**：✔ 四种定位方式全部验证通过，`count()` 命中数量与页面结构相符。

---

### 2. 任务2：内容提取专项练习

内容提取按“看得见的文本 / 元素属性 / 一整批数据”三类分别练习：用 `inner_text()` 读取搜索按钮的可见文本；用 `inner_text()` 与 `text_content()` 对比输入框的文本（输入框无文本节点，二者均为空串，输入值需用 `input_value()`）；用 `get_attribute()` 读取 `placeholder` 与 `name` 属性；用 `all_text_contents()` 批量读取 `#s-top-left` 下全部导航文本；用 `evaluate_all()` 在页面内用 JS 映射所有 `a[href]` 的绝对地址。

**关键代码**（完整代码见 `lab08/task2_extract.py`）：

```python
btn_text = page.get_by_role("button", name="百度一下").inner_text()
placeholder = page.locator("#kw").get_attribute("placeholder")
nav_texts = page.locator("#s-top-left a").all_text_contents()
hrefs = page.locator("a[href]").evaluate_all("els => els.map(e => e.href)")
print("按钮文本：", btn_text)
print("placeholder：", placeholder)
print("导航数量：", len(nav_texts), nav_texts[:5])
print("链接数量：", len(hrefs), "前 3 个：", hrefs[:3])
```

**运行结果**（`output/run_task2.txt`、`output/task2_extract.csv`）：

- 按钮文本为「百度一下」；
- 输入框 `inner_text` 与 `text_content` 均为空串，`input_value()` 才能读取输入值；
- `placeholder` 为百度首页当时的热搜词（本次运行读到「普京：希望与乌克兰永久和平」，该属性随页面内容动态变化，说明脚本不应写死具体文案）；`name` 属性为 `wd`；
- 导航链接共 **21** 条（完整列表见 `output/task2_nav_links.csv`）；带 `href` 的链接共 **69** 条，前 3 个为 `http://news.baidu.com/`、`https://www.hao123.com/?src=from_pc`、`http://map.baidu.com/`（全部地址见 `output/task2_hrefs.csv`）。

![图4 任务2 核心代码 task2_extract.run()](images/04_task2_code.png)

![图5 任务2 运行输出：文本 / 属性 / 批量提取结果](images/05_task2_result.png)

**完成情况**：✔ 完成三类内容提取方法练习，批量文本与链接均已落盘 CSV。

---

### 3. 任务3：页面交互操作练习

交互需要稳定的表单控件，本任务先编写本地测试页 `form_demo.html`：包含文本框 `#username`、下拉框 `#city`（北京 beijing / 上海 shanghai / 广州 guangzhou）、复选框 `#agreement` 与提交按钮 `#submit`，并用 JavaScript 校验后在 `#result` 中显示提交结果。随后通过 `file:///` 绝对路径打开该页面，依次执行输入、下拉选择、勾选、悬停和点击提交。

**关键代码**（完整代码见 `lab08/task3_form_interact.py`）：

```python
page.goto(FORM_PAGE.as_uri(), wait_until="load", timeout=NAV_TIMEOUT)
page.locator("#username").fill("zhangsan")
print("输入框值：", page.locator("#username").input_value())
page.locator("#city").select_option(label="上海")
print("下拉选中值：", page.locator("#city").input_value())
page.locator("#agreement").check()
print("复选框状态：", page.locator("#agreement").is_checked())
page.locator("#submit").hover()
page.locator("#submit").click()
page.wait_for_selector("#result.ok", timeout=WAIT_TIMEOUT)
print("提交结果：", page.locator("#result").inner_text())
```

**运行结果**（`output/run_task3.txt`、`output/task3_form.csv`）：

- 页面地址为 `file:///D:/ai_project_homework/ai_project09/lab08/form_demo.html`；
- 输入框值为 `zhangsan`；按 label 选择「上海」后，下拉框的 `value` 为 `shanghai`、显示文本为「上海」，二者不同；
- 复选框状态为 `True`；悬停后按钮出现 hover 样式；
- 点击提交后 `#result` 文本为「提交成功：用户名=zhangsan，城市=上海（value=shanghai），已同意协议=true」。

| 步骤 | 操作 | 读取结果 |
| --- | --- | --- |
| 输入 | `locator('#username').fill('zhangsan')` | zhangsan |
| 下拉选择 | `locator('#city').select_option(label='上海')` | value=shanghai，label=上海 |
| 勾选 | `locator('#agreement').check()` | True |
| 悬停 | `locator('#submit').hover()` | 已悬停在提交按钮 |
| 提交 | `locator('#submit').click()` | 提交成功：用户名=zhangsan，城市=上海（value=shanghai），已同意协议=true |

![图6 任务3 填写完成、悬停提交按钮时的 form_demo.html 页面](images/06_task3_form_before.png)

![图7 任务3 提交成功后的页面（#result 显示提交结果）](images/07_task3_form_after.png)

![图8 任务3 核心代码 task3_form_interact.run()](images/08_task3_code.png)

![图9 任务3 运行输出：各步骤读取值与提交结果](images/09_task3_result.png)

**完成情况**：✔ 输入、下拉、勾选、悬停、提交完整流程执行成功，页面状态与读取值一致。

---

### 4. 任务4：动态 JS 渲染页面爬取 + CSV 保存

动态页面数据由异步请求填充，等待策略按代价从低到高依次为：`goto` 的 `wait_until` 参数（`commit` / `domcontentloaded` / `load` / `networkidle`）、`wait_for_selector`（元素出现且可见）、`wait_for_function`（某个 JS 表达式为真）、`wait_for_timeout`（固定毫秒，尽量少用）。本任务用两个场景验证：百度图片的滚动懒加载与电影列表站的点击翻页增量爬取。

#### （1）百度图片滚动加载

访问 `https://image.baidu.com/search/index?tn=baiduimage&word=风景`（`wait_until="domcontentloaded"`），等待 3 秒后统计满足 `naturalWidth>=200` 且 `naturalHeight>=150` 的有效大图数量，然后连续 3 次 `page.mouse.wheel(0, 1500)` 并各等待 2.5 秒后重新统计。百度图片的类名带哈希，不能依赖类名计数，因此使用实际渲染尺寸过滤图标与 logo。

```python
page.goto(IMAGE_SEARCH_URL, wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
page.wait_for_timeout(3000)

def count_imgs():
    return page.evaluate("""() => Array.from(document.querySelectorAll('img'))
        .filter(i => i.naturalWidth >= 200 && i.naturalHeight >= 150).length""")

before = count_imgs()
for round_no in range(1, 4):
    page.mouse.wheel(0, 1500)
    page.wait_for_timeout(2500)
    print("第", round_no, "次滚动后：", count_imgs(), "张")
after = count_imgs()
print("滚动前", before, "滚动后", after, "增量", after - before)
```

**实测结果**（`output/task4_scroll.csv`）：页面标题「风景_百度图片搜索」；滚动前有效大图 45 张，第 1 次滚动后 90 张，第 2 次 124 张，第 3 次 172 张，滚动后共 172 张、增量 127 张，说明 `wheel` 滚动确实触发了懒加载，新图片不断追加到页面。

![图10 任务4（1）百度图片滚动加载运行输出](images/10_task4_scroll_result.png)

![图11 任务4（1）百度图片滚动加载后的页面截图](images/11_task4_scroll_page.png)

#### （2）电影列表站增量爬取

目标为 `https://ssr1.scrape.center/`：先 `goto` 并等待 `networkidle`，再 `wait_for_selector(".el-card h2", timeout=20000)` 等卡片渲染。该站使用 Element UI 栅格，每个 `.el-col-md-4` 只是半列（封面列与信息列分开），因此以整个 `.el-card` 作为循环单位，解析 `h2` 书名、`p.score` 评分、`.categories button` 类型、`.info` 行的地区/时长与上映时间、`a.name` 的详情链接。翻页时使用 `.el-pagination .btn-next`，按钮不存在或不可用时终止；点击后必须用 `wait_for_function` 等“首条标题发生变化”，而不是重新等 `.el-card`（元素一直存在，会立即返回上一页数据）；同时用集合按书名去重。

```python
def parse_card(card, page_no, seq):
    name = card.locator("h2").inner_text().strip()
    score = card.locator("p.score").inner_text().strip()
    categories = card.locator(".categories button").all_inner_texts()
    infos = card.locator(".info").all_inner_texts()
    region, duration = [x.strip() for x in infos[0].split("/")]
    release = infos[1].replace("上映", "").strip()
    href = card.locator("a.name").get_attribute("href") or ""
    return {"序号": seq, "书名": name, "类型": "/".join(categories),
            "地区": region, "上映时间": release, "时长": duration,
            "评分": score, "详情链接": "https://ssr1.scrape.center" + href,
            "页码": page_no}

# 翻页核心：等首条标题变化，再继续解析下一页
first = page.locator(".el-card h2").first.inner_text().strip()
nxt.click()
page.wait_for_function(
    "prev => { const el = document.querySelector('.el-card h2');"
    " return el && el.innerText.trim() !== prev; }",
    arg=first, timeout=15000)
```

**采集结果**（`output/run_task4.txt`、`output/task4_movies_pages.csv`、`output/movies.csv`）：共点击翻页 10 页，每页 10 张卡片、新增 10 条，第 10 页后下一页按钮不可用终止；累计采集 100 条、去重后仍 100 条（0 重复），保存为 `movies.csv`（9 列：序号、书名、类型、地区、上映时间、时长、评分、详情链接、页码，编码 utf-8-sig）。

| 序号 | 书名 | 类型 | 地区 | 上映时间 | 时长 | 评分 | 详情链接 | 页码 |
| ---: | --- | --- | --- | --- | --- | ---: | --- | ---: |
| 1 | 霸王别姬 - Farewell My Concubine | 剧情/爱情 | 中国内地、中国香港 | 1993-07-26 | 171 分钟 | 9.5 | `.../detail/1` | 1 |
| 2 | 这个杀手不太冷 - Léon | 剧情/动作/犯罪 | 法国 | 1994-09-14 | 110 分钟 | 9.5 | `.../detail/2` | 1 |
| 3 | 肖申克的救赎 - The Shawshank Redemption | 剧情/犯罪 | 美国 | 1994-09-10 | 142 分钟 | 9.5 | `.../detail/3` | 1 |
| 4 | 泰坦尼克号 - Titanic | 剧情/爱情/灾难 | 美国 | 1998-04-03 | 194 分钟 | 9.5 | `.../detail/4` | 1 |
| 5 | 罗马假日 - Roman Holiday | 剧情/喜剧/爱情 | 美国 | 1953-08-20 | 118 分钟 | 9.5 | `.../detail/5` | 1 |

![图12 任务4（2）核心代码 parse_card() 与 crawl_pages()](images/12_task4_movies_code.png)

![图13 任务4（2）电影列表站逐页采集运行输出](images/13_task4_movies_result.png)

![图14 电影列表站采集结果（前 10 条 / 共 100 条）](images/14_movies_table.png)

![图15 电影列表站第 1 页真实页面截图](images/15_task4_movies_page.png)

**完成情况**：✔ 图片滚动加载有效大图由 45 张增至 172 张；电影站 10 页 100 条完整采集且无重复，保存 `movies.csv`。

---

### 5. 一键运行与输出文件

`main.py` 依次调用任务 1~4 的 `run()`，每个任务的输出同时写入 `output/run_taskN.txt` 与总日志 `output/run_all.txt`，末尾输出运行汇总 `output/run_summary.txt`。本次 4 个任务全部成功：任务 1 批量命中 71 个、其余三种各 1 个；任务 2 导航 21 条、链接 69 条；任务 3 提交成功；任务 4 图片加载 45→172 张、电影采集 100 条。

![图16 output 结果文件清单](images/16_output_files.png)

![图17 main.py 一键运行汇总](images/17_main_all.png)

## 四、遇到的问题和解决方法

1. **问题**：等待百度输入框 `#kw` 可见时超时，日志提示 `locator resolved to hidden <input id="kw" type="hidden">`。
   **原因**：百度首页改版后，`#kw` 变为隐藏域，实际可见的对话输入框是 `textarea#chat-textarea`；`wait_for_selector` 默认等待 visible 会超时。
   **解决**：任务 1、2 只是读取元素属性与统计数量，改为 `page.wait_for_selector("#kw", state="attached", timeout=WAIT_TIMEOUT)` 等待节点挂载即可；同时用 `count()` 确认命中。

2. **问题**：内容提取时输入框的 `inner_text()` 与 `text_content()` 都返回空字符串，`placeholder` 每次运行还不一样。
   **原因**：input 元素的当前内容不在文本节点中，而在 `value` 属性里；`placeholder` 是百度热搜词，随页面实时变化。
   **解决**：输入值改用 `input_value()` 读取；`placeholder` 仅作为 `get_attribute()` 的演示，不写死具体文案，报告按本次运行实测值记录（本次为「普京：希望与乌克兰永久和平」）。

3. **问题**：电影站直接按 `.el-col-md-4` 遍历时，一部电影被拆成封面列与信息列两段，字段错位。
   **原因**：该站使用 Element UI 栅格布局，每张卡片由两个半列组成。
   **解决**：改用整个 `.el-card` 作为循环单位，再在其内部分别定位 `h2`、`p.score`、`.categories button`、`.info` 等子元素，得到完整的 9 个字段。

4. **问题**：翻页后读到的仍是上一页数据，出现重复或漏页。
   **原因**：翻页后 `.el-card` 元素一直存在，若只 `wait_for_selector(".el-card")` 会立即返回，读到的仍是旧 DOM。
   **解决**：点击下一页前记录首条书名，点击后 `wait_for_function` 等首条标题与旧值不同，再开始解析；并用 `seen` 集合按书名去重、以下一页按钮不可用作为终止条件。

5. **问题**：百度图片滚动后无法用类名统计新增图片。
   **原因**：百度图片的类名带哈希，每次发版都会变化，且页面混有图标、logo 等小图。
   **解决**：改用所有 `img` 的实际渲染尺寸过滤（`naturalWidth>=200` 且 `naturalHeight>=150`），并在每次 wheel 后等待 2.5 秒再统计，实测 45→90→124→172 张。

6. **问题**：用 Excel 打开 `movies.csv` 时中文乱码。
   **原因**：只用 utf-8 写入缺少 BOM，Excel 按本地编码解析。
   **解决**：`save_csv()` 统一使用 `encoding="utf-8-sig"`，电影名、类型、地区等中文在 Excel 中正常显示。

## 五、未解决的问题

- 百度图片滚动加载只做了 3 次滚动用于验证懒加载机制，未继续滚动采集全量图片，也未把图片列表保存为结构化文件（本任务重点在滚动等待与数量验证，图片文件下载未做）。
- 百度首页的 `placeholder` 热搜词、链接数量会随页面内容与改版变化，脚本已避免写死这些动态值，但选择器仍需在页面大改版后重新核对。
- `form_demo.html` 为本地模拟表单页，没有真实后端与网络请求；后续若对真实站点提交表单，还需处理验证码、CSRF Token 等反爬机制。
- 电影站与图片站的类名/接口由第三方维护，采集结果仅用于课程实验，未做并发与大规模抓取。

## 六、本次实验用到的重要知识点或代码

1. **四大元素定位方式**：CSS 选择器（`#id`、`.class`、标签、属性选择器）速度最快，适用于有稳定 id/class 的元素，如 `locator("#kw")`；XPath 用 `xpath=//*[@id='kw']` 可沿层级与属性组合定位，适合 CSS 难表达的复杂结构；语义化定位 `get_by_role("button", name="百度一下")` 按角色与可访问名称匹配，贴近用户视角，对按钮、链接、表单标签最稳定；批量定位 `locator("a")` 一次返回全部匹配元素，可配合 `count()`、`all_text_contents()`、`nth(i)` 使用。实际编码应优先选择语义稳定、不易随改版失效的方式，并用 `count()` 先确认命中数。
2. **内容提取**：`inner_text()` 取元素渲染后的可见文本（空白被规整、隐藏元素取不到）；`text_content()` 取节点内全部文本（包含隐藏内容）；`get_attribute(name)` 取属性值，属性不存在返回 `None` 需判空；`input_value()` 取输入框当前值；`all_text_contents()` 按文档顺序批量返回多个元素的文本列表；`evaluate_all("els => ...")` 在页面内用 JS 批量映射，适合一次取多个属性并自定义返回结构。
3. **页面交互操作**：`fill()` 清空并输入文本；`select_option(value= / label= / index=)` 选择下拉项，页面显示文字与 value 可能不同（如显示「上海」而 value 为 `shanghai`）；`check()` / `uncheck()` 操作复选框，`is_checked()` 读取状态；`hover()` 触发悬停样式；`click()` 点击提交；`input_value()` 读取输入值；本地页面用 `file:///` 绝对路径打开，代码中用 `Path.as_uri()` 生成。
4. **自动等待机制**：Playwright 对 locator 的 `click`、`fill`、`check`、`select_option` 等操作内置自动等待：元素挂载、可见、稳定（停止动画）、已启用、能接收事件后才执行，默认超时由 timeout 控制，无需手写 sleep。严格模式下定位器命中多个元素会报 strict mode violation，可用 `.first`、`.nth(n)` 或缩小范围；元素存在但不可见时操作会超时，需先滚动到视口或检查可见性；`count()` 不等待可见，是检查选择器是否有效的第一道手段。
5. **动态页面处理**：页面级等待用 `goto(wait_until="commit" | "domcontentloaded" | "load" | "networkidle")`；元素级等待用 `page.wait_for_selector()`；内容是否更新用 `page.wait_for_function()`（如翻页后等首条标题变化）；固定等待 `page.wait_for_timeout()` 仅用于确实难判断的懒加载场景。滚动加载用 `page.mouse.wheel(0, dy)` 或 `scrollTo` 触发懒加载，并按渲染尺寸等稳定特征过滤；增量爬取用集合去重、以下一页按钮不存在/不可用或首条内容变化作为翻页判据；CSV 落盘使用 `utf-8-sig`，保证 Excel 正确识别中文。

## 七、实验结论

1. 掌握了 CSS、XPath、语义化、批量四种定位方式：在百度首页上 `#kw`、`xpath=//*[@id='kw']`、`get_by_role("button", name="百度一下")` 均命中 1 个，`locator("a")` 命中 71 个；同时验证 `#su`、`#chat-submit-button` 已失效（count=0），`#ci-submit-button` 命中 1 个。
2. 完成了文本、属性、批量三类内容提取：按钮文本「百度一下」；输入框 `inner_text`/`text_content` 均为空，需用 `input_value()`；`placeholder` 为动态热搜词；导航文本 21 条、链接地址 69 条，全部结果写入 CSV。
3. 在本地 `form_demo.html` 上完成输入、下拉、勾选、悬停、点击提交完整流程：输入值 zhangsan，下拉显示「上海」而 value 为 shanghai，复选框 True，提交结果正确显示在 `#result`；同时注意到输入框是隐藏域 `#kw`，等待时应使用 `state="attached"`。
4. 百度图片滚动加载在 3 次 wheel 后有效大图由 45 张增至 172 张（+127 张），验证了滚动触发懒加载与按渲染尺寸过滤的稳定性。
5. 电影列表站通过等待首条标题变化实现可靠翻页，以 `.el-card` 为解析单位、集合去重，完整采集 10 页 100 条电影数据（9 列，0 重复）并保存为 utf-8-sig 的 `movies.csv`。
6. 通过本实验理解了四类等待策略的适用边界与 Playwright 自动等待机制，能够独立完成从静态页面定位提取到动态页面滚动/翻页增量采集并落盘的完整流程，达到实验要求。

## 八、截图清单

| 编号 | 文件 | 说明 |
| --- | --- | --- |
| 图1 | `images/01_task1_code.png` | 任务1 核心代码 task1_locators.run() |
| 图2 | `images/02_task1_result.png` | 任务1 运行输出：四种定位方式命中数量 |
| 图3 | `images/03_task1_baidu_page.png` | 任务1 百度首页页面截图 |
| 图4 | `images/04_task2_code.png` | 任务2 核心代码 task2_extract.run() |
| 图5 | `images/05_task2_result.png` | 任务2 运行输出：文本 / 属性 / 批量提取结果 |
| 图6 | `images/06_task3_form_before.png` | 任务3 填写完成、悬停提交按钮时的表单页 |
| 图7 | `images/07_task3_form_after.png` | 任务3 提交成功后的表单页 |
| 图8 | `images/08_task3_code.png` | 任务3 核心代码 task3_form_interact.run() |
| 图9 | `images/09_task3_result.png` | 任务3 运行输出：各步骤读取值与提交结果 |
| 图10 | `images/10_task4_scroll_result.png` | 任务4（1）百度图片滚动加载运行输出 |
| 图11 | `images/11_task4_scroll_page.png` | 任务4（1）百度图片滚动加载后的页面截图 |
| 图12 | `images/12_task4_movies_code.png` | 任务4（2）核心代码 parse_card() 与 crawl_pages() |
| 图13 | `images/13_task4_movies_result.png` | 任务4（2）电影列表站逐页采集运行输出 |
| 图14 | `images/14_movies_table.png` | 电影列表站采集结果前 10 条（共 100 条） |
| 图15 | `images/15_task4_movies_page.png` | 电影列表站第 1 页真实页面截图 |
| 图16 | `images/16_output_files.png` | output 结果文件清单 |
| 图17 | `images/17_main_all.png` | main.py 一键运行汇总 |
