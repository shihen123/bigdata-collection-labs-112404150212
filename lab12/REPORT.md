# 实验12 Playwright 综合实践四：分页、滚动加载与 Cookie 持久化实战 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验项目：实践12 Playwright 综合实践四——分页、滚动加载与 Cookie 持久化实战
- 实验时间：2026 年 12 月 25 日

## 一、实验目的与要求

### 1. 实验目的

本次实验在掌握 Playwright 基础操作、元素定位交互与反爬隐身配置的基础上，进一步掌握 Playwright 实现分页翻页爬取（点击“下一页”方式与 URL 规律翻页）与无限滚动加载爬取的方法，掌握登录态 Cookie 的保存与复用，实现免登录访问；能够综合运用 Playwright 各项技术（stealth 隐身、登录或 Cookie 复用、分页爬取、结构化数据提取、随机延时、CSV 保存）完成完整的数据采集项目，并能够区分浏览器渲染爬虫与接口爬虫的适用场景，为真实业务场景下的数据采集方案选型打下基础。

### 2. 实验内容和要求

1. 任务一：分页翻页爬取（25 分钟）——掌握点击“下一页”方式翻页、URL 规律翻页两种方式，并掌握翻页终止条件的设置；
2. 任务二：无限滚动加载爬取（20 分钟）——掌握模拟滚动到底部触发懒加载的爬取方法，设置终止条件避免无限循环，并对滚动加载的重复数据去重；
3. 任务三：登录操作与 Cookie 保存（25 分钟）——掌握执行登录、通过 storage_state 保存登录态 Cookie、复用 Cookie 实现免登录并验证登录状态；
4. 任务四：综合项目实践（20 分钟）——综合运用 stealth 隐身配置、登录或 Cookie 复用、分页爬取、提取至少 5 个字段的结构化数据、随机延时防反爬，并将数据保存为 CSV 文件。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 调用的包 | playwright 1.66.1（`sync_playwright` 同步 API）、playwright-stealth 2.0.3（任务四隐身）、random / csv（标准库）、Pillow 12.2.0（渲染报告截图）；`requirements.txt`：playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4，由 `playwright install chromium` 下载到 `D:\ms-playwright` |
| 调试和运行环境 | PyCharm 2026.2.3（`lab12/` 工程）+ 命令行 C 盘 Python 3.10.8；练习站 quotes.toscrape.com（静态/滚动页），教学登录平台 `http://47.94.134.73` |
| 输出与截图 | `lab12/output/`（books.csv、quotes_next.csv、quotes_scroll.csv 等 10 个 CSV、登录态文件 `login_state.json` 与运行日志）；`lab12/images/`（16 张截图，编号 01~16 与图1~图16 对应） |

## 三、实验内容与完成情况

本实验在 `lab12/` 目录下搭建工程：`config.py` 集中管理站点地址、视口、超时、演示账号与登录态文件路径；`browser_utils.py` 封装日志落盘、浏览器/上下文创建与 `save_csv()`；4 个任务脚本分别对应翻页、滚动加载、登录态保存复用与综合项目；`main.py` 依次调用 `run()` 一键运行，`make_shots.py` 基于真实源码、日志与 CSV 生成报告截图。

```text
lab12/
├── config.py                     站点、超时、演示账号、STATE_FILE 路径
├── browser_utils.py              日志落盘、浏览器/上下文、CSV 保存
├── task1_pagination_quotes.py    任务1：点击 Next 与 /page/N/ 两种翻页
├── task2_infinite_scroll.py      任务2：滚动加载 + 高度判据 + 去重
├── task3_login_cookie.py         任务3：登录保存、复用验证、无 Cookie 对照
├── task4_books_crawler.py        任务4：Stealth + 登录态 + 分页采集新书列表
├── main.py / make_shots.py / requirements.txt
├── output/                       CSV、运行日志、login_state.json（不入库）
├── images/                       16 张截图（编号 01~16）
├── README.md / REPORT.md
└── 实验报告-12-洪英杰-112404150212.docx
```

### 1. 任务1：分页翻页爬取（点击 Next 与 URL 规律）

练习站 `quotes.toscrape.com` 为英文名言静态站，每页 10 条、共 10 页 100 条，下一页地址为 `/page/N/`（结尾斜杠不能省）。任务分别实现两种翻页方式：方式一在页面中点击 `li.next a`，当 `li.next a` 的 `count()` 为 0 时终止；方式二按地址规律直接 `goto /page/N/`，循环 1~10 页。每页解析 `.quote` 卡片中的 `.text`、`.author` 与 `.tags .tag`，最后比较两种方式的（名言, 作者）集合是否一致。

**关键代码**（完整代码见 `lab12/task1_pagination_quotes.py`）：

```python
# 方式一：点击 Next
page.goto(f"{BASE}/", wait_until="domcontentloaded", timeout=NAV_TIMEOUT)
page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
while True:
    records = read_page(page, page_no)
    nxt = page.locator("li.next a")
    if nxt.count() == 0:
        print("li.next a 数量为 0，翻页终止")
        break
    nxt.first.click()
    page.wait_for_load_state("domcontentloaded")
    page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
    page_no += 1

# 方式二：地址规律 /page/N/
for n in range(1, 11):
    page.goto(f"{BASE}/page/{n}/", wait_until="domcontentloaded")
    page.wait_for_selector(".quote", timeout=WAIT_TIMEOUT)
    print(n, page.locator(".quote").count())
```

**运行结果**（`output/run_task1.txt`、`output/task1_compare.csv`）：方式一点击 Next 依次访问第 1~10 页，每页 10 条，第 10 页后 `li.next a` 数量为 0 自动终止，共 100 条；方式二按 `/page/1/` ~ `/page/10/` 访问，每页 10 条，共 100 条；两种方式去重后均为 100 条，集合完全一致（True）。采集结果保存为 `output/quotes_next.csv`（5 列：页码、页内序号、名言、作者、标签），每页统计保存为 `output/task1_url_pattern.csv`。

![图1 任务1 核心代码 crawl_by_click() 与 crawl_by_url()](images/01_task1_code.png)

![图2 任务1 两种翻页方式运行输出](images/02_task1_result.png)

![图3 任务1 quotes.toscrape.com 第 1 页真实页面截图](images/03_task1_quotes_page.png)

**完成情况**：✔ 两种翻页方式各采集 10 页 100 条，均正确终止且结果集合一致。

---

### 2. 任务2：无限滚动加载爬取

无限滚动的判断依据是页面高度是否还在增长：每轮先收集当前页面全部 `.quote` 条目并用（名言, 作者）集合去重，然后执行 `window.scrollTo(0, document.body.scrollHeight)` 滚动到底部，随机等待 0.8~1.5 秒后重新读取 `document.body.scrollHeight`；若高度与上一轮相同则 `stable` 加 1，连续两轮不变才退出，避免加载尚未完成时高度还没更新就误判到底；若高度变化则重置 `stable` 并更新 `last_height`。每轮统计写入 `round_rows`，便于复盘加载过程。

**关键代码**（完整代码见 `lab12/task2_infinite_scroll.py`）：

```python
last_height, stable, rounds = 0, 0, 0
while True:
    rounds += 1
    cards = page.locator(".quote")
    for i in range(cards.count()):
        card = cards.nth(i)
        key = (card.locator(".text").inner_text().strip(),
               card.locator(".author").inner_text().strip())
        if key not in seen:
            seen.add(key)
            records.append([len(records) + 1, key[0], key[1], tags])
    page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    page.wait_for_timeout(random.uniform(0.8, 1.5) * 1000)
    new_height = page.evaluate("document.body.scrollHeight")
    if new_height == last_height:
        stable += 1
        if stable >= 2:
            print("连续两轮高度不变，判定已滚动到底")
            break
    else:
        stable = 0
        last_height = new_height
```

**运行结果**（`output/run_task2.txt`、`output/task2_scroll_rounds.csv`、`output/quotes_scroll.csv`）：初始条目 10 条、`scrollHeight=1605`；第 1 轮滚动后高度 3554、页面 20 条、累计去重 10 条；第 2~8 轮每轮页面增加 10 条、累计去重增加 10 条；第 9 轮高度达到 15911、页面 100 条、累计去重 90 条；第 10 轮高度仍为 15911、页面 100 条、新增 10 条后累计 100 条；第 11 轮高度 15911、新增 0 条，连续两轮高度不变，判定到底。共滚动 11 轮，最终高度 15911px，去重后采集 100 条名言（0 重复），保存 `quotes_scroll.csv`（序号、名言、作者、标签 4 列）。

| 轮次 | 滚动后高度(px) | 页面条目数 | 本轮新增 | 累计去重 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 3554 | 20 | 10 | 10 |
| 2 | 5118 | 30 | 10 | 20 |
| 3 | 6579 | 40 | 10 | 30 |
| … | … | … | … | … |
| 9 | 15911 | 100 | 10 | 90 |
| 10 | 15911 | 100 | 10 | 100 |
| 11 | 15911 | 100 | 0 | 100 |

![图4 任务2 核心代码 collect_by_scroll()：高度判据 + 连续两轮不变 + 去重](images/04_task2_code.png)

![图5 任务2 无限滚动加载运行输出（11 轮加载过程）](images/05_task2_result.png)

![图6 任务2 滚动到底部后的页面截图（已加载 100 条）](images/06_task2_scroll_page.png)

**完成情况**：✔ 按高度判据滚动 11 轮后正确停止，去重后完整采集 100 条名言。

---

### 3. 任务3：登录操作与 Cookie 保存 / 复用 / 无 Cookie 对照

教学平台 `http://47.94.134.73` 采用传统表单登录：GET `/login` 显示登录表单，POST 提交成功后 302 跳转到首页 `/`，服务端下发名为 `session` 的会话 Cookie，页面出现「退出登录」与「欢迎用户：abc01」。任务分三个阶段验证登录态：① 登录保存：有头模式打开 `/login`，定位 `[name=username]` 与 `[name=password]` 填入演示账号（账号密码可通过环境变量 `LAB12_USER` / `LAB12_PASS` 覆盖），用 `page.expect_navigation()` 捕获点击提交后的整页跳转，确认出现「退出登录」后调用 `context.storage_state(path=...)` 保存 Cookie 与 localStorage；② 复用访问：新建上下文时传入 storage_state 文件，访问首页应直接进入登录态；③ 无 Cookie 对照：空白上下文访问首页，应被重定向回 `/login`。

**关键代码**（完整代码见 `lab12/task3_login_cookie.py`）：

```python
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(locale="zh-CN")
    page = context.new_page()
    page.goto(f"{BASE}/login", wait_until="domcontentloaded")
    page.locator("[name=username]").fill(LAB_USER)
    page.locator("[name=password]").fill(LAB_PASS)
    with page.expect_navigation(timeout=20000):
        page.locator("button[type=submit]").click()
    if page.locator("text=退出登录").count() == 0:
        raise RuntimeError("登录失败")
    context.storage_state(path=str(STATE_FILE))

# 复用：新建上下文时加载 state 文件
context = browser.new_context(storage_state=str(STATE_FILE))
page = context.new_page()
page.goto(f"{BASE}/", wait_until="domcontentloaded")
print("已登录：", page.locator("text=退出登录").count() > 0)
```

**运行结果**（`output/run_task3.txt`、`output/task3_compare.csv`）：阶段一登录页标题「登录」，提交后 URL 为 `http://47.94.134.73/` 并出现「退出登录」，`storage_state` 保存为 `output/login_state.json`，其中包含 Cookie 1 条 `[session(domain=47.94.134.73)]`、localStorage 来源 0 个（日志不打印 Cookie 值）；阶段二加载 state 文件访问首页，URL 为 `http://47.94.134.73/`，「退出登录」存在，页面提示「欢迎用户：abc01」，免登录验证成功；阶段三无 Cookie 访问首页被重定向到 `http://47.94.134.73/login`，未登录。

| 阶段 | 是否登录 | 最终 URL | 判定依据 |
| --- | --- | --- | --- |
| 阶段一 登录保存 | True | `http://47.94.134.73/` | 提交后出现「退出登录」，`storage_state` 已存盘 |
| 阶段二 复用访问 | True | `http://47.94.134.73/` | 加载 state 文件后直接进入首页并显示「退出登录」 |
| 阶段三 无 Cookie 对照 | False | `http://47.94.134.73/login` | 空白上下文访问首页被重定向回 `/login` |

![图7 任务3 核心代码 login_and_save() 与 reuse_and_verify()](images/07_task3_login_code.png)

![图8 任务3 三阶段登录态验证运行输出](images/08_task3_result.png)

![图9 任务3 教学平台登录页真实截图](images/09_task3_login_page.png)

![图10 任务3 登录成功后首页截图（右上角显示欢迎用户与退出登录）](images/10_task3_logged_home.png)

**完成情况**：✔ 登录态保存成功，复用后免登录访问成功，无 Cookie 对照被正确重定向到登录页。

---

### 4. 任务4：综合项目实践 —— 带登录态分页采集新书列表

综合项目把 stealth 隐身、登录态复用、分页、字段对齐、随机延时与落盘串成完整链路。使用 `Stealth(navigator_languages_override=("zh-CN","zh")).use_sync(sync_playwright())` 包裹浏览器，以 `headless=False` 启动 Chromium，`new_context(storage_state="output/login_state.json", locale="zh-CN")` 复用任务三保存的登录态。进入列表页后先判断 `/login` 是否出现在 URL 中，若出现说明登录态失效应立即停止，而不是继续等表格超时；否则等待 `table tbody tr` 渲染，并从分页栏 `.pagination a.page-link` 的数字中读取最大页码作为总页数。

表格共 13 列，按位置取字段时必须与表头逐列对齐：书名在 td2、国籍 td3、作者 td4、出版年月 td5、出版社 td6、价格 td7、装帧 td8、评分 td9、评价人数 td10、豆瓣链接 td11 内 `a[href]`、入库时间 td12。本次实际输出 13 列：序号、书名、国籍、作者、出版年月、出版社、价格、装帧、评分、评价人数、豆瓣链接、入库时间、来源页码（序号为自增编号，来源页码记录数据所在页，原表 13 列中除封面与操作外的 11 个业务字段全部保留）。

**关键代码**（完整代码见 `lab12/task4_books_crawler.py`）：

```python
stealth = Stealth(navigator_languages_override=("zh-CN", "zh"))
with stealth.use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(storage_state=str(STATE_FILE),
                                  locale="zh-CN", viewport=VIEWPORT)
    page = context.new_page()
    page.goto(f"{BASE}/?page=1", wait_until="domcontentloaded")
    if "/login" in page.url:
        raise RuntimeError("登录态失效，请先重新登录保存")
    page.wait_for_selector("table tbody tr", timeout=WAIT_TIMEOUT)
    total_pages = page.evaluate('''() => Math.max(...Array.from(
        document.querySelectorAll('.pagination a.page-link'))
        .map(a => parseInt(a.textContent.trim(), 10)).filter(Number.isFinite))''')
    for page_no in range(1, total_pages + 1):
        page.goto(f"{BASE}/?page={page_no}", wait_until="domcontentloaded")
        if "/login" in page.url:
            break
        page.wait_for_selector("table tbody tr", timeout=WAIT_TIMEOUT)
        for i in range(page.locator("table tbody tr").count()):
            r = page.locator("table tbody tr").nth(i)
            link = r.locator("td:nth-child(11) a").get_attribute("href") or ""
            record = [cell(r, 2), cell(r, 3), cell(r, 4), cell(r, 5), cell(r, 6),
                      cell(r, 7), cell(r, 8), cell(r, 9), cell(r, 10), link,
                      cell(r, 12), page_no]
        page.wait_for_timeout(random.uniform(0.8, 1.5) * 1000)
```

**数据获取与清洗细节**：以（书名, 豆瓣链接）作为去重键，重复记录跳过；出版年月、评分、价格等字段可能为空，属于源数据缺失而不是选择器错误，保持空字符串写入 CSV；链接取 `td:nth-child(11) a` 的 `href`（指向 book.douban.com 详情页）。

**运行结果**（`output/run_task4.txt`、`output/task4_pages.csv`、`output/books.csv`）：

1. 登录态有效，分页栏显示总页数 **55**（指导书编写时为 51 页，站点当前数据已增长到 55 页；脚本未写死页数，而是从分页栏动态读取最大页码）；
2. 逐页采集 55 页：第 1~54 页每页 10 条，第 55 页 7 条，合计 **547 条**；日志每 5 页打印一次进度（5→50 条、10→100 条、…、50→500 条、55→547 条）；
3. 共保存 547 条 × 13 列到 `output/books.csv`（utf-8-sig）；以（书名, 豆瓣链接）去重后仍为 547 条；547 条记录对应 543 个不同的豆瓣链接（个别链接对应不同版本/条目），出版社共 94 个；
4. 源数据缺失情况统计：评分缺失 282 条、出版年月缺失 227 条、价格缺失 46 条，均如实保留为空，未因字段为空修改选择器或丢弃整行。

| 序号 | 书名（节选前 5 条） | 作者 | 出版社 | 价格 | 评分 | 页码 |
| ---: | --- | --- | --- | --- | ---: | ---: |
| 1 | 斩杀线：美国中产一夜返贫的真相 | 布莱恩·巴斯 | 浙江人民出版社 | 78.00元 | — | 1 |
| 2 | 未失之物的经济学 | 安妮·卡森 | 四川人民出版社 | 58.00 | 9.1 | 1 |
| 3 | 某种物质的爱 | 千先兰 | 广西师范大学出版社 | 58 | 8.2 | 1 |
| 4 | 后人类女性主义 | 罗西·布拉伊多蒂 | 上海社会科学院出版社 | 72.00元 | — | 1 |
| 5 | 欧·亨利反转故事集 | 欧·亨利 | 文汇出版社 | 39.00元 | 8.5 | 1 |

![图11 任务4 核心代码 parse_rows() 与 crawl_books()](images/11_task4_books_code.png)

![图12 任务4 登录态分页采集运行输出（55 页 547 条）](images/12_task4_result.png)

![图13 任务4 新书列表采集结果前 10 条（共 547 条）](images/13_task4_books_table.png)

![图14 任务4 登录后新书列表页真实截图](images/14_task4_books_page.png)

**完成情况**：✔ 登录态有效，动态读取 55 页并完整采集 547 条 × 13 列，保存 `books.csv`。

---

### 5. 一键运行与输出文件

`main.py` 依次调用任务 1~4 的 `run()`，任务 3 在任务 4 之前执行并重新生成 `output/login_state.json` 供任务 4 复用，输出写入 `output/run_taskN.txt` 与 `output/run_all.txt`，末尾输出运行汇总 `output/run_summary.txt`。4 个任务全部成功。

![图15 output 结果文件清单](images/15_output_files.png)

![图16 main.py 一键运行汇总](images/16_main_all.png)

## 四、遇到的问题和解决方法

1. **问题**：指导书说明新书列表共 51 页，但实际运行分页栏显示 55 页，若按固定 51 页采集会漏掉 4 页数据。
   **原因**：站点数据随时间增加，总页数会变化；写死 `MAX_PAGES` 无法适应数据增长。
   **解决**：从 `.pagination a.page-link` 的数字中读取最大页码作为 `total_pages`，本次自动识别为 55 页，采集 54×10+7=547 条；同时在分页结束处打印实际页数便于核对。

2. **问题**：访问 `?page=56`（超出总页数）时页面不报错，仍返回最后一页的 7 条数据，若按“空表格”判断结束会陷入重复采集。
   **原因**：服务端对超出范围的页码做了钳制，返回最后一页内容。
   **解决**：不依赖空结果判断终止，改用分页栏解析出的 `total_pages` 控制循环；并用（书名, 豆瓣链接）集合去重、每页记录页码，双重防止重复与死循环。

3. **问题**：登录态失效后若直接 `wait_for_selector("table tbody tr")` 会白等 45 秒后报超时，而非提示登录失败。
   **原因**：服务端对未登录请求 302 重定向到 `/login`，登录页没有图书表格。
   **解决**：每次 `goto` 后先判断 `"/login" in page.url`，若是立即抛出提示或停止采集；登录操作使用 `page.expect_navigation()` 捕获整页跳转后再判断「退出登录」，避免提交后页面尚未跳转就误判失败。

4. **问题**：无限滚动页面滚动到底后，同一批条目会在后续轮次反复出现；只看高度下降或立即退出容易漏数据。
   **原因**：滚动加载把新条目追加在已有列表后，每轮读取整个列表会重复命中旧条目；且懒加载存在异步延迟，高度不会立刻更新。
   **解决**：用（名言, 作者）集合去重；连续两轮 `scrollHeight` 不变才退出（本次第 10、11 轮高度均为 15911 后终止）；每轮打印高度、条目数、新增数与累计数便于确认加载过程。

5. **问题**：登录态文件 `output/login_state.json` 含 session Cookie，若误提交到 GitHub 等于泄露账号凭据。
   **原因**：`storage_state` 保存了 cookies 与 localStorage 原始值，属于敏感凭据。
   **解决**：将 `lab12/output/login_state.json` 写入 `.gitignore`；脚本只输出 Cookie 名称与域名、不打印值；演示账号密码支持环境变量覆盖，报告与日志中不包含 Cookie 值。

6. **问题**：`quotes.toscrape.com` 翻页地址结尾斜杠 `/page/N/` 去掉后会重定向，浪费一次等待；CSV 用 Excel 打开需正确显示中文。
   **原因**：站点对不带斜杠的地址做 301/302 重定向；无 BOM 的 UTF-8 CSV 在 Excel 中按本地编码解析。
   **解决**：URL 统一写成 `f"{BASE}/page/{n}/"` 带结尾斜杠；`save_csv()` 统一使用 `encoding="utf-8-sig"`，保证中文姓名、书名、名言在 Excel 中不乱码。

## 五、未解决的问题

- 教学平台的新书数据会随时间更新（本次为 55 页 547 条，指导书编写时为 51 页），报告中的数据为本次运行时刻的快照；脚本已动态读取总页数，但跨时期对比仍需记录采集时间。
- 登录态为服务端 session Cookie，存在过期时间；过期后任务四会检测到 `/login` 重定向并停止，需要重新运行任务三登录保存。当前未实现自动重新登录与定时续期。
- 源数据存在较多缺失字段（评分缺失 282 条、出版年月缺失 227 条、价格缺失 46 条），本实验按要求如实落盘，未做补全或清洗；后续如需分析可再按业务规则处理。
- 任务四使用 Stealth 与随机延时降低自动化特征，但未处理验证码与更强风控；实验仅采集教学平台公开练习数据，登录态文件不随代码分发。
- `quotes.toscrape.com` 只有 100 条名言、结构简单，适合验证翻页与滚动算法；对于由内部容器滚动、Ajax 分页（如 spa1.scrape.center）的站点，需要改用条目数量增长或接口请求等方案，后续可继续实践。

## 六、本次实验用到的重要知识点或代码

1. **无限滚动加载爬取**：核心是“滚动触发加载 + 高度判据终止 + 集合去重”。步骤：① 打开页面并 `wait_for_selector(".quote")` 等待首屏条目；② 每轮读取当前全部条目，用（文本, 作者）等稳定键放入 `seen` 集合去重后再追加到结果；③ 执行 `window.scrollTo(0, document.body.scrollHeight)` 或 `page.mouse.wheel(0, dy)` 滚动到底部触发懒加载；④ 随机等待约 0.8~1.5 秒（`page.wait_for_timeout(random.uniform(...)*1000)`）；⑤ 重新读取 `document.body.scrollHeight`，若与上一轮相同则 `stable+1`，连续两轮相同才退出，否则重置 `stable` 并更新高度；同时加最大轮数安全阀。注意高度判据只适用于整页滚动（body 高度会增长）；若页面是内部容器滚动，body 高度恒定，应改为判断滚动容器自身的 `scrollHeight` 或条目数量是否继续增长。
2. **Cookie 安全**：① 把 `storage_state` / `login_state.json` 视同账号密码，写入 `.gitignore`，绝不提交到代码仓库或随报告分发；② 脚本日志只打印 Cookie 名称、域名与条数，不打印 Cookie 值；③ 账号密码优先从环境变量读取（`LAB12_USER` / `LAB12_PASS`），不把真实个人密码硬编码进仓库；④ 登录态按域名生效，只对生成它的目标站点使用，换站必须重新登录，不跨站复用；⑤ 服务端 session Cookie 应设置 HttpOnly、Secure、SameSite（由站点负责），并关注过期时间，登录态失效时检测 `/login` 重定向后停止采集并重新登录；⑥ 采集遵守目标网站 robots.txt 与使用条款，不采集个人隐私数据，不在公共设备保存登录态文件；⑦ 若需长期运行，使用后及时删除 state 文件或使用完即失效的临时会话。
3. **两种翻页方式与终止条件**：点击翻页适用于按钮式分页（地址不变或由脚本控制），终止条件是下一页按钮不存在或不可用（`li.next a count()==0`、`.btn-next disabled`）；地址规律翻页适用于页码出现在 URL 中的站点（`/page/N/`、`?page=N`），终止条件是页码超出总页数或返回空列表。能动态读取总页数时优先动态读取，避免写死页数；翻页后要等待新页内容出现（`wait_for_selector` 或 `wait_for_function` 等首条变化），不能只等容器元素。
4. **storage_state 登录态保存与复用**：`context.storage_state(path="state.json")` 把当前上下文的 cookies 与 localStorage 写入 JSON；`browser.new_context(storage_state="state.json")` 可在新上下文加载该文件直接恢复登录态。它只对同一域名有效；传统表单提交用 `page.expect_navigation()` 包裹 `click()` 捕获整页跳转；登录成功判定可看登录后才会出现的元素（如「退出登录」）。
5. **随机延时与隐身的组合**：任务四使用 `Stealth(navigator_languages_override=("zh-CN","zh")).use_sync(sync_playwright())` 包裹浏览器，配合 `storage_state` 复用登录态；每页采集后 `page.wait_for_timeout(random.uniform(0.8,1.5)*1000)` 随机延时，降低单位时间请求数特征；请求失败或重定向到 `/login` 时先判 URL 再决定是否继续。
6. **CSV 落盘与编码**：使用 `csv.writer` 写入，`open(..., newline="", encoding="utf-8-sig")`；utf-8-sig 带 BOM，Excel 能正确识别中文；字段中含逗号、引号时 csv 模块会自动转义。每条记录保留来源页码等溯源字段便于核对。

## 七、实验结论

1. 在 `quotes.toscrape.com` 上完成两种翻页：点击 Next 以 `li.next a` 不存在为终止条件，URL 规律按 `/page/N/` 访问 1~10 页；两种方式均采集 10 页 100 条，去重后 100 条且集合完全一致。
2. 在 `quotes.toscrape.com/scroll` 上实现无限滚动：以 `scrollHeight` 连续两轮不变为终止条件，共滚动 11 轮（最终高度 15911px），用（名言, 作者）集合去重后完整采集 100 条名言，0 重复。
3. 完成登录态全流程验证：教学平台表单登录后保存 `output/login_state.json`（1 条 session Cookie）；新建上下文加载 state 后免登录访问首页并显示「欢迎用户：abc01」；无 Cookie 对照被重定向到 `/login`。
4. 综合项目将 Stealth 隐身、storage_state 复用、分页采集、字段对齐、随机延时与 CSV 落盘串联：动态读取分页栏得到 55 页，采集 547 条 × 13 列保存 `books.csv`，按（书名, 豆瓣链接）去重无重复；同时识别并处理了源数据缺失（评分缺失 282 条、出版年月缺失 227 条、价格缺失 46 条）。
5. 通过本实验掌握了分页/滚动加载的终止条件设计、去重方法、登录态保存与复用以及敏感凭据的保护措施，能够独立完成带登录态的完整数据采集流程，达到实验要求。

## 八、截图清单

| 编号 | 文件 | 说明 |
| --- | --- | --- |
| 图1 | `images/01_task1_code.png` | 任务1 核心代码 `crawl_by_click()` 与 `crawl_by_url()` |
| 图2 | `images/02_task1_result.png` | 任务1 两种翻页方式运行输出 |
| 图3 | `images/03_task1_quotes_page.png` | 任务1 quotes.toscrape.com 第 1 页真实页面截图 |
| 图4 | `images/04_task2_code.png` | 任务2 核心代码 `collect_by_scroll()` |
| 图5 | `images/05_task2_result.png` | 任务2 无限滚动加载运行输出（11 轮） |
| 图6 | `images/06_task2_scroll_page.png` | 任务2 滚动到底部后的页面截图 |
| 图7 | `images/07_task3_login_code.png` | 任务3 核心代码 `login_and_save()` 与 `reuse_and_verify()` |
| 图8 | `images/08_task3_result.png` | 任务3 三阶段登录态验证运行输出 |
| 图9 | `images/09_task3_login_page.png` | 任务3 教学平台登录页真实截图 |
| 图10 | `images/10_task3_logged_home.png` | 任务3 登录成功后首页截图 |
| 图11 | `images/11_task4_books_code.png` | 任务4 核心代码 `parse_rows()` 与 `crawl_books()` |
| 图12 | `images/12_task4_result.png` | 任务4 登录态分页采集运行输出（55 页 547 条） |
| 图13 | `images/13_task4_books_table.png` | 任务4 新书列表采集结果前 10 条（共 547 条） |
| 图14 | `images/14_task4_books_page.png` | 任务4 登录后新书列表页真实截图 |
| 图15 | `images/15_output_files.png` | output 结果文件清单 |
| 图16 | `images/16_main_all.png` | main.py 一键运行汇总 |
