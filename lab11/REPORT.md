# 实验11 Playwright 综合实践三：反爬隐身与指纹伪装 实验报告

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验项目：实践11 Playwright 综合实践三——反爬隐身与指纹伪装
- 实验时间：2026 年 12 月 25 日

## 一、实验目的与要求

### 1. 实验目的

本次实验在掌握 Playwright 基础操作与元素定位交互的基础上，进一步学习反爬检测的原理与常见手段，理解 `navigator.webdriver` 属性检测、浏览器指纹检测（Canvas、WebGL、AudioContext）、User-Agent 一致性检测、鼠标行为和输入模式分析、请求频率检测等反爬检测机制；掌握 playwright-stealth 指纹隐身配置，掌握修改 User-Agent、设置额外请求头、修改视口与屏幕参数、在原型层覆盖 webdriver 属性等浏览器指纹伪装方法；掌握随机延时防反爬配置与模拟人类行为的方法；理解反爬指纹绕过原理，并能结合 stealth、随机延时与指纹伪装完成综合实践。

### 2. 实验内容和要求

1. 任务一：反爬检测原理分析（15 分钟）——理解常见反爬检测手段，并访问 bot.sannysoft.com 查看未隐身时的基线检测结果；
2. 任务二：playwright-stealth 配置（20 分钟）——安装 playwright-stealth 并按 2.x 正确写法应用隐身，对比验证隐身前后的检测结果差异；
3. 任务三：浏览器指纹与请求头伪装（20 分钟）——掌握修改 User-Agent、设置额外请求头、修改视口与屏幕参数、在原型层禁用 webdriver 属性等伪装方法；
4. 任务四：随机延时与反爬综合实践（25 分钟）——实现随机延时策略与模拟人类行为，结合 stealth、随机延时与指纹伪装访问检测站，验证是否通过检测并提取数据保存。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 调用的包 | playwright 1.66.1（`sync_playwright` 同步 API）、playwright-stealth 2.0.3（`Stealth` 类，2.x API）、random 与 time（标准库）、Pillow 12.2.0（渲染报告截图）；`requirements.txt`：playwright>=1.66.0、playwright-stealth>=2.0.3、Pillow>=10.0.0 |
| 浏览器内核 | Chromium 161.0.8219.4（`playwright install chromium` 下载到 `D:\ms-playwright`）；有头模式 `headless=False` 运行，WebGL 使用本机 NVIDIA GeForce RTX 5060 Laptop GPU |
| 调试和运行环境 | PyCharm 2026.2.3（`lab11/` 工程）+ 命令行 C 盘 Python 3.10.8；测试站点为 bot.sannysoft.com（境外站点，导航超时设 90 秒） |
| 输出与截图 | `lab11/output/`（5 个 CSV 与运行日志）；`lab11/images/`（17 张截图，编号 01~17 与图1~图17 对应） |

## 三、实验内容与完成情况

本实验在 `lab11/` 目录下搭建工程：`config.py` 集中管理检测站地址、统一指纹参数（UA、视口、屏幕、语言、时区、额外请求头）与超时；`browser_utils.py` 封装日志落盘、bot.sannysoft 检测表解析 `parse_bot_tables()`、指纹字段读取 `bot_info()` 与会话管理；4 个任务脚本各自可独立运行，`main.py` 依次调用 `run()` 完成一键运行，`make_shots.py` 根据真实源码、日志与 CSV 生成报告截图。

```text
lab11/
├── config.py                 检测站地址、USER_AGENT/视口/屏幕/语言/时区/请求头
├── browser_utils.py          日志落盘、检测表解析、bot_info()、CSV 保存
├── task1_baseline.py         任务1：未隐身基线访问 bot.sannysoft.com
├── task2_stealth.py          任务2：playwright-stealth 2.x 隐身前后对比
├── task3_fingerprint.py      任务3：手动指纹 + 请求头 + 原型层 webdriver 覆盖
├── task4_human_behavior.py   任务4：随机延时/人类行为 + 综合隐身 + 数据提取
├── main.py / make_shots.py / requirements.txt
├── output/                   5 个 CSV 与运行日志
├── images/                   17 张截图（编号 01~17）
├── README.md / REPORT.md
└── 实验报告-11-洪英杰-112404150212.docx
```

### 1. 任务1：反爬检测原理分析（未隐身基线）

检测方通常从五个维度判断访问者是否为自动化程序，可靠程度由低到高如下：`navigator.webdriver` 属性（最低，最易被覆盖）→ UA 与特征一致性 → 请求频率与 Cookie/登录态 → 行为模式（鼠标轨迹、输入节奏、滚动方式）→ 浏览器指纹（Canvas、WebGL、AudioContext、字体与插件，伪造成本最高）。

任务一使用有头模式（`headless=False`）直接启动 Chromium 访问 `https://bot.sannysoft.com/`，使用 `wait_until="domcontentloaded"` 与 90 秒超时，等待检测表渲染后读取 `navigator.webdriver`、User-Agent、语言、视口、屏幕、插件数，并解析两张检测表：`#fp` 第一张主检测表共 11 项，`#fp2` 指纹扫描表共 20 项。

**关键代码**（完整代码见 `lab11/task1_baseline.py` 与 `browser_utils.py`）：

```python
with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(locale="zh-CN", viewport={"width": 1920, "height": 1080})
    page = context.new_page()
    page.goto("https://bot.sannysoft.com/", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_selector("table", timeout=45000)
    page.wait_for_timeout(3500)
    info = bot_info(page)
    rows = parse_bot_tables(page)
    print("navigator.webdriver =", info["webdriver"])
    print("User-Agent =", info["userAgent"])
```

**基线结果**（`output/run_task1.txt`、`output/task1_baseline.csv`）：

1. 页面标题 Antibot；`navigator.webdriver = True`；User-Agent 为 `Mozilla/5.0 (Windows NT 10.0; Win64; x64) … Chrome/161.0.0.0 Safari/537.36`；语言 `zh-CN`；平台 `Win32`；视口与屏幕均为 1920×1080；插件数 5；
2. 主检测表 11 项：通过 **10** 项、失败 **1** 项。失败项为 `WebDriver (New) -> present (failed)`，页面上该行标红；其余 `Chrome (New)`、`Plugins Length`、`WebGL Vendor/Renderer` 等在有头模式下均通过；
3. 指纹扫描表 20 项：通过 20 项、失败 0 项、警告 0 项（有头模式具备完整 Chrome 对象、PDF 插件与真实 GPU 信息）。

![图1 任务1 未隐身基线运行输出](images/01_task1_result.png)

![图2 任务1 未隐身时检测页（WebDriver 一行标红 failed）](images/02_task1_bot_baseline.png)

**完成情况**：✔ 取得未隐身基线：`navigator.webdriver=True`，主检测表 WebDriver 项失败，其余 10 项通过。

---

### 2. 任务2：playwright-stealth 配置与隐身前后对比

playwright-stealth 2.x 与 1.x 的调用方式完全不同：2.x 只导出 `Stealth` 类，需要在创建 Playwright 实例之前把整个 `sync_playwright()` 上下文管理器包起来，而不是对 page 单独调用 `stealth_sync()`。`use_sync` 通过劫持 `launch` 与 `new_context`，在上下文创建时自动注入脚本并附加启动参数，因此必须包住 `sync_playwright()`。本次安装 playwright-stealth 2.0.3，配置 `navigator_languages_override=("zh-CN", "zh")` 使语言与中文环境一致。

**关键代码**（完整代码见 `lab11/task2_stealth.py`）：

```python
from playwright_stealth import Stealth

stealth = Stealth(navigator_languages_override=("zh-CN", "zh"))
with stealth.use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(locale="zh-CN", viewport={"width": 1920, "height": 1080})
    page = context.new_page()
    page.goto("https://bot.sannysoft.com/", wait_until="domcontentloaded", timeout=90000)
    page.wait_for_selector("table", timeout=45000)
    page.wait_for_timeout(3500)
    print("navigator.webdriver =", page.evaluate("navigator.webdriver"))
```

**对比结果**（`output/task2_compare.csv`）：

| 阶段 | navigator.webdriver | hasOwnProperty | languages | User-Agent | 主检测通过/失败 | 指纹扫描通过/失败/警告 | 判定 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 未隐身基线 | True | False | zh-CN | Chrome/161.0.0.0 | 10 / 1 | 20 / 0 / 0 | 未通过 |
| Stealth 隐身 | **False** | False | zh-CN/zh | Chrome/161.0.0.0 | **11 / 0** | 20 / 0 / 0 | **通过** |

**结果分析**：基线中失败项只有「WebDriver (New) -> present (failed)」；应用 Stealth 后 `navigator.webdriver` 由 True 变为 False，WebDriver 项变为「missing (passed)」，主检测表 11 项全部通过，指纹扫描 20 项也全部通过；语言由 `zh-CN` 变为 `zh-CN/zh`，与中文环境一致；同时页面显示 Stealth 默认将 WebGL 伪装为 Intel Inc. / Intel Iris OpenGL Engine，而基线为真实 NVIDIA 显卡。该表说明仅覆盖 `navigator.webdriver` 即可通过该公开检测页的主表，但默认 WebGL 伪装会与真实硬件不一致，在综合实践（任务四）中通过 `webgl_vendor=False` 保留真实显卡信息。

![图3 任务2 核心代码 probe_stealth()：Stealth().use_sync() 包裹 sync_playwright()](images/03_task2_code.png)

![图4 任务2 隐身前后运行输出对比](images/04_task2_result.png)

![图5 任务2 Stealth 隐身后的检测页（11 项全部绿色通过）](images/05_task2_bot_stealth.png)

![图6 任务2 隐身前后检测结果对比表](images/06_task2_compare_table.png)

**完成情况**：✔ Stealth 隐身前后 webdriver 由 True→False，主检测失败 1→0 项，指纹扫描保持 20 项全通过，判定由未通过变为通过。

---

### 3. 任务3：浏览器指纹与请求头伪装

除依赖插件外，也可以手动设置上下文参数完成指纹伪装，关键是各项之间必须自洽：UA 声明 Windows 上的 Chrome 161，则视口与屏幕应为常见桌面分辨率 1920×1080，语言为 zh-CN，时区为 Asia/Shanghai，请求头 Accept-Language 与页面语言一致，并附加 Referer。`navigator.webdriver` 的覆盖必须放在原型层 `Navigator.prototype` 上，不能写到 `navigator` 实例上，否则检测方用 `hasOwnProperty` 会立即识破。

**关键代码**（完整代码见 `lab11/task3_fingerprint.py`）：

```python
INIT_SCRIPT = '''Object.defineProperty(Navigator.prototype, "webdriver", {
    get: () => false
});'''

context = browser.new_context(
    user_agent=USER_AGENT, locale="zh-CN",
    viewport={"width": 1920, "height": 1080},
    screen={"width": 1920, "height": 1080},
    timezone_id="Asia/Shanghai",
    extra_http_headers={"Accept-Language": "zh-CN,zh;q=0.9",
                        "Referer": "https://www.baidu.com/"})
page = context.new_page()
page.add_init_script(INIT_SCRIPT)
print(page.evaluate("navigator.webdriver"))                     # False
print(page.evaluate("Object.prototype.hasOwnProperty.call(navigator, 'webdriver')"))  # False
```

**运行结果**（`output/run_task3.txt`、`output/task3_fingerprint.csv`）：`navigator.webdriver=False`，`hasOwnProperty('webdriver')=False`；`navigator.language` 为 `zh-CN`；视口与屏幕均为 1920×1080；请求头 `Accept-Language` 实测为 `zh-CN`，`Referer` 为 `https://www.baidu.com/`；主检测表 11 项全部通过（WebDriver (New) 为 missing (passed)），指纹扫描 20 项全部通过。一致性检查共 10 项全部通过：

| 检查项 | 期望值 | 实际值 | 结果 |
| --- | --- | --- | --- |
| navigator.webdriver | False | False | 通过 |
| hasOwnProperty('webdriver') | False | False | 通过 |
| User-Agent | Chrome/161.0.0.0 | 与配置一致 | 通过 |
| navigator.language | zh-CN | zh-CN | 通过 |
| navigator.languages 含 zh-CN | 含 zh-CN | zh-CN | 通过 |
| screen 分辨率 | 1920×1080 | 1920×1080 | 通过 |
| viewport 视口 | 1920×1080 | 1920×1080 | 通过 |
| 请求头 Accept-Language | 含 zh-CN | zh-CN | 通过 |
| 请求头 Referer | https://www.baidu.com/ | https://www.baidu.com/ | 通过 |
| 主检测表 WebDriver 项 | missing (passed) | missing (passed) | 通过 |

![图7 任务3 指纹上下文参数与原型层 webdriver 覆盖代码](images/07_task3_code.png)

![图8 任务3 指纹伪装运行输出与 10 项一致性检查](images/08_task3_result.png)

![图9 任务3 手动指纹伪装后的检测页（全部通过）](images/09_task3_bot_fingerprint.png)

**完成情况**：✔ 10 项指纹/请求头/原型覆盖检查全部一致，`webdriver=False` 且 `hasOwnProperty=False`，检测页主表与指纹扫描全部通过。

---

### 4. 任务4：随机延时、人类行为模拟与综合隐身实践

指纹处理完还有行为层：固定间隔的请求、瞬移的鼠标、均匀的输入节奏都会在日志中形成明显特征。本任务实现四个可复用函数：`random_delay()` 在给定区间取随机秒数并 `page.wait_for_timeout`；`human_mouse_move()` 在视口内随机生成目标点，以 15~30 步移动；`human_scroll()` 分段随机滚动 200~600px、每次间隔 300~900ms；`human_type()` 先点击输入框，再用 `press_sequentially(text, delay=random.uniform(80,160))` 逐字符输入（delay 单位为毫秒，不能再传秒数）。随后用 `combined_session()` 将 `Stealth(zh-CN, webgl_vendor=False, chrome_runtime=True)`、手动指纹参数与有头模式组合，访问检测页并提取公开名言数据。

**关键代码**（完整代码见 `lab11/task4_human_behavior.py`）：

```python
def random_delay(page, lo=1.0, hi=3.0, label=""):
    ms = random.uniform(lo, hi) * 1000
    print(f"  [延时] {label} {ms / 1000:.2f}s")
    page.wait_for_timeout(ms)

def human_mouse_move(page):
    page.mouse.move(random.randint(100, 900), random.randint(100, 600),
                    steps=random.randint(15, 30))

def human_scroll(page, times=3):
    for _ in range(times):
        page.mouse.wheel(0, random.randint(200, 600))
        page.wait_for_timeout(random.randint(300, 900))

def human_type(locator, text):
    locator.click()
    locator.press_sequentially(text, delay=random.uniform(80, 160))

stealth = Stealth(navigator_languages_override=("zh-CN", "zh"),
                  webgl_vendor=False, chrome_runtime=True)
with stealth.use_sync(sync_playwright()) as p:
    browser = p.chromium.launch(headless=False)
    context = browser.new_context(user_agent=USER_AGENT, locale="zh-CN",
                                  viewport={"width": 1920, "height": 1080},
                                  screen={"width": 1920, "height": 1080},
                                  timezone_id="Asia/Shanghai", extra_http_headers=EXTRA_HEADERS)
    page = context.new_page()
    page.goto("https://bot.sannysoft.com/", wait_until="commit", timeout=90000)
    page.wait_for_selector("table", timeout=45000)
    page.wait_for_timeout(3500)
    random_delay(page, 1, 2, "检测页加载后")
    human_mouse_move(page)
    human_scroll(page, 2)
    print("webdriver =", page.evaluate("navigator.webdriver"))
```

**运行结果**（`output/run_task4.txt`）：

1. **检测页**：加载后随机延时 1.90s；鼠标移动到 (345, 228) 分 16 步；向下滚动 215px、263px；`navigator.webdriver=False`，`hasOwnProperty('webdriver')=False`；`languages` 为 `['zh-CN','zh']`；视口与屏幕 1920×1080；主检测表 11 项全部通过、失败 0；指纹扫描 20 项全部通过、失败 0；WebGL 保持真实 NVIDIA 显卡信息；
2. **数据提取**：在同样隐身配置下访问 quotes.toscrape.com，加载后延时 1.63s、随机移动鼠标、分 2 次滚动；提取首页 10 条名言（名言文本、作者、标签 4 列），完整内容见 `output/task4_quotes.csv`；
3. **人类行为输入**：在百度首页对可见输入框 `#chat-textarea` 调用 `human_type`，逐字符输入「大数据采集」，字符间隔约 148ms，输入框当前值回读为「大数据采集」；
4. 综合流程耗时 17.7s，综合隐身判定：通过；提取名言 10 条。

![图10 任务4 核心代码：行为模拟函数与 combined_session()](images/10_task4_code.png)

![图11 任务4 综合隐身、延时、数据提取与逐字符输入运行输出](images/11_task4_result.png)

![图12 任务4 综合隐身配置下的检测页（11 项全部通过，WebGL 为真实 NVIDIA）](images/12_task4_bot_combined.png)

![图13 任务4 综合检测结果明细（主检测表 11 项全部通过）](images/13_task4_detection_table.png)

![图14 任务4 综合配置下提取的 10 条名言数据](images/14_task4_quotes_table.png)

![图15 任务4 quotes.toscrape.com 真实页面截图](images/15_task4_quotes_page.png)

**完成情况**：✔ 综合隐身通过检测（主表 11/0、扫描 20/0），提取名言 10 条，`human_type` 输入验证成功。

---

### 5. 一键运行与输出文件

`main.py` 依次调用任务 1~4 的 `run()`，输出同时写入 `output/run_taskN.txt` 与 `output/run_all.txt`，末尾生成 `output/run_summary.txt`。4 个任务全部成功。

![图16 output 结果文件清单](images/16_output_files.png)

![图17 main.py 一键运行汇总](images/17_main_all.png)

## 四、遇到的问题和解决方法

1. **问题**：按 1.x 资料导入 `stealth_sync` 时报 `ImportError`。
   **原因**：本次安装的是 playwright-stealth 2.0.3，2.x 已移除 `stealth_sync` 等函数，只导出 `Stealth` 类；且 `use_sync` 必须包住 `sync_playwright()`。
   **解决**：改为 `from playwright_stealth import Stealth`；`stealth = Stealth(...)`；`with stealth.use_sync(sync_playwright()) as p:` 启动浏览器与上下文。

2. **问题**：检测页底部有永不完成的资源，按默认 `load` 等待 `page.goto` 会超时；境外站点偶发延迟较大。
   **原因**：bot.sannysoft.com 故意放置未完成资源用于图片尺寸检测，`load` 事件不会正常触发，且站点在境外存在网络抖动。
   **解决**：导航使用 `wait_until="domcontentloaded"`（任务四使用 `commit`）并把超时提高到 90 秒，随后 `wait_for_selector("table")` 等待检测表真正渲染，再固定等待 3.5 秒读取结果。

3. **问题**：Stealth 隐身生效后语言变成英文，或 WebGL 显示为 Intel 与真实显卡矛盾。
   **原因**：Stealth 默认 `navigator_languages_override=('en-US','en')`，且默认 `webgl_vendor=True` 会伪装为 Intel Inc.。
   **解决**：显式设置 `navigator_languages_override=('zh-CN','zh')`；综合实践设置 `webgl_vendor=False` 保留真实 NVIDIA 显卡信息，`chrome_runtime=True` 补齐 `window.chrome`，各项指纹保持自洽。

4. **问题**：直接写 `Object.defineProperty(navigator, 'webdriver', ...)` 容易被检测为实例自有属性。
   **原因**：检测方常用 `Object.prototype.hasOwnProperty.call(navigator,'webdriver')` 判断属性是否本来存在；在实例上新增属性会返回 True。
   **解决**：只在 `Navigator.prototype` 上定义 getter，自检 `navigator.webdriver` 为 False 且 `hasOwnProperty` 也为 False（本次实测两项均通过）。

5. **问题**：`human_type` 使用 `press_sequentially` 时如果把秒当毫秒传给 delay，输入几乎没有间隔；百度首页 `#kw` 为隐藏域无法点击。
   **原因**：`press_sequentially` 的 delay 单位是毫秒；百度首页改版后 `#kw` 为 hidden input，可见输入框为 `textarea#chat-textarea`。
   **解决**：delay 取 `random.uniform(80,160)` 毫秒；输入框改为定位可见的 `#chat-textarea`，先 `click()` 再逐字符输入，实测输入「大数据采集」间隔约 148ms，回读一致。

6. **问题**：把随机延时、指纹伪装叠加后担心特征冲突导致效果变差。
   **原因**：多层注入可能相互覆盖，或 UA/语言/屏幕/WebGL 之间不自洽。
   **解决**：只保留一层 Stealth 注入 + 一组手动上下文参数，统一 UA 为 Chrome/161、视口与屏幕 1920×1080、语言 zh-CN、时区 Asia/Shanghai；检测结果验证 11+20 项全部通过。

## 五、未解决的问题

- 本实验只在公开检测页 bot.sannysoft.com 上验证，检测项有限；真实商业网站的风控还包含 Canvas/AudioContext 指纹、TLS 指纹、IP 信誉与长期行为建模，本实验不追求突破专业风控，仅用于理解检测维度与合规采集。
- `human_scroll` 使用 `mouse.wheel` 等步长滚动、`human_mouse_move` 为线性插值步进，与真人带加减速、回看、抖动的轨迹仍有差距；随机延时只能缓解请求频率特征，无法根本改变行为特征。
- Stealth 默认的 WebGL Intel 伪装与本机 NVIDIA 显卡不一致，虽然能通过公开检测页，但真实站点可能交叉比对 GPU 信息；综合实践已关闭该伪装，后续可进一步结合更贴近真实的浏览器指纹方案。
- 检测页结果受站点改版与网络状况影响，若某次访问超时需重试；反爬技术仅用于课程学习与合法采集，不用于绕过安全措施恶意爬取。

## 六、本次实验用到的重要知识点或代码

1. **未做隐身访问检测页的解决方法**：① 使用 playwright-stealth 2.x 的 `Stealth` 类包裹整个 `sync_playwright()` 上下文（`use_sync`），自动在上下文注入脚本并修正 `navigator.webdriver`、plugins、languages、chrome 对象等特征；② 手动在 `Navigator.prototype` 上覆盖 `webdriver` getter 为 false，避免实例自有属性被 `hasOwnProperty` 识别；③ 通过 `new_context` 设置自洽的 `user_agent`、`locale`、`viewport`、`screen`、`timezone` 与 `extra_http_headers`；④ 必要时开启 `chrome_runtime`、`webgl_vendor=False` 保留真实显卡；⑤ 加入随机延时与人类鼠标/滚动/逐字符输入，降低频率与行为特征；⑥ 使用有头模式或持久化上下文提升真实性。注意只做合规采集，且不要多层注入造成指纹冲突。
2. **常见反爬检测手段**：① `navigator.webdriver` 属性及其属性描述符检测（可靠程度低、易被覆盖）；② 浏览器指纹检测：Canvas、WebGL Vendor/Renderer、AudioContext、字体与插件列表（可靠程度较高、伪造成本高）；③ UA 与特征一致性检测：UA、`navigator.platform`、屏幕分辨率、语言、时区、请求头是否自洽；④ 行为模式分析：鼠标轨迹、点击位置分布、输入节奏、滚动模式；⑤ 请求频率检测：单位时间请求数、访问时段分布、是否固定间隔。此外还有 Cookie/登录态校验、验证码与 IP 频率限制等。
3. **playwright-stealth 隐身配置**：安装 `python -m pip install playwright-stealth`（本次 2.0.3）。2.x 写法：`from playwright_stealth import Stealth`；`stealth = Stealth(navigator_languages_override=("zh-CN","zh"))`；`with stealth.use_sync(sync_playwright()) as p: browser = p.chromium.launch(headless=False) …`。常用参数：`navigator_languages_override` 设为 `("zh-CN","zh")`；`webgl_vendor=False` 保留真实显卡；`chrome_runtime=True` 补齐 `window.chrome`；不要与手动注入混用。必须用 `use_sync` 包住 `sync_playwright()`，放在 `launch` 之后无效。
4. **`Stealth().use_sync()` 与 `sync_playwright()` 的关系**：`use_sync` 返回一个包装后的上下文管理器，内部劫持 `chromium.launch` 与 `browser.new_context`，在创建上下文时自动注入隐身脚本并附加启动参数；因此必须在最外层包裹 `sync_playwright()`，退出 `with` 块时同时关闭浏览器与驱动进程。
5. **手动指纹参数与原型层覆盖**：`new_context(user_agent=...)、locale=...、viewport={...}、screen={...}、timezone_id=...、extra_http_headers={...}`；`screen` 与 `viewport` 应一致或合理匹配，UA 与平台/语言/屏幕保持自洽。请求头也可通过 `page.set_extra_http_headers()` 设置。`page.add_init_script("Object.defineProperty(Navigator.prototype, 'webdriver', {get: () => false});")` 在页面任何脚本执行前注入；自检 `Object.prototype.hasOwnProperty.call(navigator,'webdriver')` 为 false，说明未污染实例。
6. **随机延时与人类行为**：`random.uniform(lo, hi)` 生成随机等待，`page.wait_for_timeout` 毫秒级暂停；`page.mouse.move(x, y, steps=n)` 分步移动；`page.mouse.wheel(0, dy)` 滚动；`locator.press_sequentially(text, delay=毫秒)` 逐字符输入，delay 单位是毫秒不是秒。随机延时只能改善请求频率特征，不能伪造真实鼠标轨迹。

## 七、实验结论

1. 未隐身基线访问 bot.sannysoft.com：`navigator.webdriver=True`，主检测表 11 项中 10 项通过、1 项失败（`WebDriver (New) -> present (failed)` 标红），指纹扫描 20 项全通过，说明自动化标志是最直接但最易被覆盖的检测点。
2. 使用 playwright-stealth 2.0.3 的 `Stealth(navigator_languages_override=("zh-CN","zh"))` 与 `use_sync` 包裹 `sync_playwright()` 后，`navigator.webdriver` 由 True 变为 False，主检测表 11/11 全部通过，指纹扫描 20/20 通过，判定由未通过变为通过。
3. 手动配置 UA（Chrome/161.0.0.0）、视口与屏幕（1920×1080）、语言 zh-CN、时区 Asia/Shanghai、Accept-Language 与 Referer 请求头，并在 `Navigator.prototype` 覆盖 webdriver 后，10 项一致性检查全部通过，`webdriver=False` 且 `hasOwnProperty=False`，主检测表与指纹扫描全部通过。
4. 实现了 `random_delay`、`human_mouse_move`、`human_scroll`、`human_type` 四个行为模拟函数；综合 Stealth（`webgl_vendor=False`、`chrome_runtime=True`）+ 手动指纹 + 随机延时 + 有头模式访问检测页，主检测表 11/11、指纹扫描 20/20 全部通过，并成功提取 quotes.toscrape.com 10 条名言、在百度首页逐字符输入「大数据采集」（约 148ms/字符）。
5. 理解了反爬检测的五类维度及各自可靠程度，掌握了 playwright-stealth 2.x、原型层覆盖与指纹一致性原则，也认识到随机延时与简单步进的局限：本实验仅用于课程学习与合规采集，不能保证通过真实商业站点的风控。

## 八、截图清单

| 编号 | 文件 | 说明 |
| --- | --- | --- |
| 图1 | `images/01_task1_result.png` | 任务1 未隐身基线运行输出 |
| 图2 | `images/02_task1_bot_baseline.png` | 任务1 未隐身检测页（WebDriver 标红 failed） |
| 图3 | `images/03_task2_code.png` | 任务2 核心代码 `Stealth().use_sync()` |
| 图4 | `images/04_task2_result.png` | 任务2 隐身前后运行输出对比 |
| 图5 | `images/05_task2_bot_stealth.png` | 任务2 Stealth 隐身检测页（11 项全通过） |
| 图6 | `images/06_task2_compare_table.png` | 任务2 隐身前后检测结果对比表 |
| 图7 | `images/07_task3_code.png` | 任务3 指纹参数与原型层覆盖代码 |
| 图8 | `images/08_task3_result.png` | 任务3 运行输出与 10 项一致性检查 |
| 图9 | `images/09_task3_bot_fingerprint.png` | 任务3 手动指纹伪装后的检测页 |
| 图10 | `images/10_task4_code.png` | 任务4 行为模拟函数与 `combined_session()` |
| 图11 | `images/11_task4_result.png` | 任务4 综合隐身与数据提取运行输出 |
| 图12 | `images/12_task4_bot_combined.png` | 任务4 综合隐身检测页（真实 NVIDIA WebGL） |
| 图13 | `images/13_task4_detection_table.png` | 任务4 综合检测结果明细 |
| 图14 | `images/14_task4_quotes_table.png` | 任务4 提取的 10 条名言数据 |
| 图15 | `images/15_task4_quotes_page.png` | 任务4 quotes.toscrape.com 页面截图 |
| 图16 | `images/16_output_files.png` | output 结果文件清单 |
| 图17 | `images/17_main_all.png` | main.py 一键运行汇总 |
