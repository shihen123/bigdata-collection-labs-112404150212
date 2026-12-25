# 实验7 Playwright 实践（一）：基础操作

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班
- 课程：大数据采集与处理
- 指导教师：李芬芬
- 实验内容：Playwright 环境搭建、浏览器启动与页面访问、无头/有头模式对比、页面截图与信息获取、浏览器上下文隔离、软科中国大学排名采集（2026 主榜前 10 + 2020—2026 年度对比）

## 一、实验目标

1. 完成 Playwright 的安装与配置，下载 Chromium 浏览器内核，能用命令确认版本号并列出已装内核；
2. 掌握 `sync_playwright` 同步 API 与 Browser → BrowserContext → Page 三层对象的使用；
3. 理解无头模式（`headless=True`）与有头模式（`headless=False`）的差异及适用场景；
4. 掌握整页截图（`full_page=True`）、元素截图与页面信息（标题、URL、源码长度）的获取方法；
5. 理解 BrowserContext 的隔离机制，能通过手动写入的 Cookie 验证两个上下文互不可见；
6. 综合运用等待机制采集 JavaScript 动态渲染的软科中国大学排名，并结构化保存为 CSV。

## 二、实验环境

| 项目 | 内容 |
| --- | --- |
| 操作系统 | Windows 11 |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 依赖包 | playwright 1.66.1（`sync_playwright` 同步 API）、Pillow（生成数据预览图） |
| 浏览器内核 | Chromium 161.0.8219.4，安装目录 `D:\ms-playwright`（`chromium-1260`、`chromium_headless_shell-1260`、`ffmpeg-1013`、`winldd-1007`） |
| 编辑器 | PyCharm 2026.2.3（`lab07/` 已配置解释器与 8 个运行配置） |
| 输出位置 | `lab07/output/`（CSV、运行日志）、`lab07/images/`（18 张截图） |

> 安装时通过 `PLAYWRIGHT_BROWSERS_PATH=D:\ms-playwright` 把内核放到 D 盘；`config.py` 在导入时设置同一环境变量，保证脚本运行时与安装时一致。

## 三、实验步骤

| 步骤 | 内容 | 产出 |
| --- | --- | --- |
| 1 | 阅读实验指导书与参考书，确认 6 项任务、环境要求与验收标准 | 需求清单 |
| 2 | 在 `lab07/` 下搭建工程：`config.py` 集中配置路径/URL/超时，`browser_utils.py` 封装浏览器启动、上下文创建与日志落盘，6 个任务脚本 + `main.py` 一键入口 | 可在 PyCharm 打开并运行的项目 |
| 3 | 安装 playwright 包并把 Chromium 内核下载到 `D:\ms-playwright`；`task1_install_check.py` 核对版本、内核目录与可执行文件 | `output/run_task1.txt`、截图 01 |
| 4 | 任务2：有头模式启动 Chromium 访问百度，输出标题与 URL，保存页面截图 | `output/run_task2.txt`、截图 02~04 |
| 5 | 任务3：同一段代码分别以无头/有头模式运行，记录启动加载耗时并对比页面信息 | `output/task3_compare.csv`、截图 05 |
| 6 | 任务4：读取页面标题/URL/源码长度，保存整页截图与搜索按钮元素截图；用 `count()` 探测失效的旧选择器 | `output/task4_page_info.txt`、截图 06~09 |
| 7 | 任务5：创建 ctx1/ctx2，在 ctx1 写入 `user=zhangsan`，对比两个上下文的 Cookie 与 BIDUPSID | `output/task5_cookies.csv`、截图 10~11 |
| 8 | 任务6：逐年打开软科 2020—2026 排名页，等 `table` 与 `tbody tr` 出现后解析表格，保存 2026 前 10 与 2020—2026 各年前 10 | 3 个 CSV、截图 12~16 |
| 9 | `main.py` 一键运行全部任务，`make_shots.py` 由真实日志/CSV 生成报告截图 | `output/run_all.txt`、截图 17~18 |
| 10 | 整理 README / REPORT 与 Word 报告，检查 git 状态并提交推送 | 报告文档 + Git 提交 |

## 四、验收标准与结果

| 任务 | 应达到的结果 | 实际结果 |
| --- | --- | --- |
| 1 安装与内核下载 | 一行命令确认版本号并列出已装内核 | playwright 1.66.1；`playwright install --list` 列出 `D:\ms-playwright` 下 4 个组件；Chromium 实际启动版本 161.0.8219.4 |
| 2 启动浏览器并访问页面 | 输出页面标题与当前 URL | 标题「百度一下，你就知道」，URL `https://www.baidu.com/`，页面源码长度 716799 |
| 3 无头与有头模式对比 | 说清差异，并各运行一次同一段代码 | 无头 1.18 s、有头 1.39 s；两种模式标题与 URL 完全一致；有头模式可见浏览器窗口，无头模式后台运行 |
| 4 页面截图与信息获取 | 生成整页截图与元素截图，读出源码长度 | 视口 1280×600、页面滚动高度 768；整页截图 `08_baidu_full.png` 1280×768；搜索按钮元素截图 `09_baidu_search_btn.png` 108×44；源码长度 716549 |
| 5 上下文隔离验证 | 用两个上下文证明 Cookie 互不可见 | ctx1 有 `user=zhangsan`（Cookie 共 10 条），ctx2 无 user（9 条）；ctx2 仍有百度匿名 Cookie 且 BIDUPSID 与 ctx1 不同；ctx1 内新开 page1b 仍能读到 user |
| 6 软科排名采集 | 抓取 2026 主榜前 10 名并结构化输出 | 2026 首页提取 30 条、前 10 名与指导书表4 **10/10 一致**；2020—2026 共 7 个年度 × 前 10 名 = 70 条 |

## 五、结果摘要

### 1. 2026 软科中国大学排名（主榜）前 10 名

| 排名 | 学校名称 | 地区 | 类型 | 总分 | 办学层次 |
| ---: | --- | --- | --- | ---: | ---: |
| 1 | 清华大学 | 北京 | 综合 | 1087.1 | 36.2 |
| 2 | 北京大学 | 北京 | 综合 | 1036.3 | 35.0 |
| 3 | 浙江大学 | 浙江 | 综合 | 895.6 | 34.9 |
| 4 | 上海交通大学 | 上海 | 综合 | 894.2 | 35.7 |
| 5 | 复旦大学 | 上海 | 综合 | 792.4 | 36.8 |
| 6 | 南京大学 | 江苏 | 综合 | 708.5 | 36.8 |
| 7 | 中国科学技术大学 | 安徽 | 理工 | 653.1 | 40.0 |
| 8 | 武汉大学 | 湖北 | 综合 | 638.7 | 32.3 |
| 9 | 华中科技大学 | 湖北 | 综合 | 638.0 | 32.6 |
| 10 | 西安交通大学 | 陕西 | 综合 | 620.8 | 33.2 |

### 2. 2020—2026 各年前三名

| 年度 | 第 1 名 | 第 2 名 | 第 3 名 |
| --- | --- | --- | --- |
| 2020 | 清华大学 852.5 | 北京大学 746.7 | 浙江大学 649.2 |
| 2021 | 清华大学 969.2 | 北京大学 855.3 | 浙江大学 768.7 |
| 2022 | 清华大学 999.4 | 北京大学 912.5 | 浙江大学 825.3 |
| 2023 | 清华大学 1004.1 | 北京大学 910.5 | 浙江大学 822.9 |
| 2024 | 清华大学 992.6 | 北京大学 898.6 | 浙江大学 793.8 |
| 2025 | 清华大学 1076.1 | 北京大学 1027.7 | 浙江大学 868.9 |
| 2026 | 清华大学 1087.1 | 北京大学 1036.3 | 浙江大学 895.6 |

> 2020—2026 七年间前三名始终是清华、北大、浙大；2024 年三校总分较 2023 年略有回落，2025 年起回升，2026 年清华、北大、浙大总分均为七年最高。

## 六、项目结构

```text
lab07/
├── config.py                    路径、URL、超时、内核目录、期望值等集中配置
├── browser_utils.py             launch_browser() / new_context() / capture_log() 公共函数
├── task1_install_check.py       任务1：版本、内核目录、playwright install --list、可执行文件校验
├── task2_visit_page.py          任务2：有头模式启动 Chromium 访问百度，输出标题与 URL
├── task3_headless_compare.py    任务3：无头/有头模式各运行一次并计时对比
├── task4_screenshot_info.py     任务4：页面信息、整页截图、选择器探测与元素截图
├── task5_context_isolation.py   任务5：两个 BrowserContext 的 Cookie 隔离验证
├── task6_shanghairanking.py     任务6：软科 2020—2026 排名采集（等待 table + tbody 行）
├── main.py                      一键运行入口：依次执行任务1~6
├── make_shots.py                由真实源码/日志/CSV 渲染报告截图
├── requirements.txt             playwright>=1.66.0、Pillow>=10.0.0
├── .idea/                       PyCharm 工程（C 盘 Python 3.10 + 8 个运行配置）
├── output/
│   ├── shanghairanking_2026_top10.csv        2026 主榜前 10 名（9 列）
│   ├── shanghairanking_2026_all.csv          2026 主榜首页 30 条
│   ├── shanghairanking_2020_2026_top10.csv   2020—2026 各年前 10 名（70 条）
│   ├── task3_compare.csv                     无头/有头模式对比结果
│   ├── task5_cookies.csv                     两个上下文的 Cookie 检查结果
│   ├── task4_page_info.txt                   任务4 页面信息
│   └── run_task1.txt ~ run_task6.txt、run_all.txt、run_summary.txt  运行日志
├── images/                      18 张截图（01~18，见下表）
├── README.md                    本文件
├── REPORT.md                    实验报告（Markdown 版）
└── 实验报告-7-洪英杰-112404150212.docx   实验报告（Word 版，已插入截图）
```

## 七、运行方式

```bash
# 1. 安装依赖（本次实验使用 C 盘 Python 3.10.8）
python -m pip install -r lab07/requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple

# 2. 下载 Chromium 内核到 D 盘（仅首次需要；国内可加镜像变量）
#    PowerShell:
#    $env:PLAYWRIGHT_BROWSERS_PATH = "D:\ms-playwright"
#    $env:PLAYWRIGHT_DOWNLOAD_HOST = "https://npmmirror.com/mirrors/playwright"
python -m playwright install chromium

# 3. 一键运行全部任务（约 40 秒；任务2、3 会短暂弹出浏览器窗口）
cd lab07
python main.py

# 也可单独运行某个任务
python task1_install_check.py
python task2_visit_page.py
python task3_headless_compare.py
python task4_screenshot_info.py
python task5_context_isolation.py
python task6_shanghairanking.py

# 4. 重新生成报告截图（需先运行 main.py）
python make_shots.py
```

PyCharm：`File → Open` 选择 `lab07` 目录，解释器已配置为 C 盘 Python 3.10.8；运行配置提供
`main (全部任务)`、`task1`~`task6` 与 `make_shots`。若在其他机器运行，请把 `config.py` 中的
`BROWSERS_PATH` 默认值改为本机内核目录，或设置同名环境变量。

## 八、截图清单（`images/`）

> 所有截图统一保存在 `images/`，文件名前缀与报告章节一一对应；`04`、`08`、`09`、`16` 为 Playwright 真实浏览器截图，其余为真实终端日志、源码或 CSV 渲染。

| 文件 | 内容 | 对应报告 |
| --- | --- | --- |
| `01_task1_version.png` | 任务1：Python/playwright 版本、内核目录、`install --list`、Chromium 实际版本 | 图1 |
| `02_task2_code.png` | 任务2 核心代码 `task2_visit_page.run()` | 图2 |
| `03_task2_result.png` | 任务2 运行输出：标题、URL、源码长度 | 图3 |
| `04_task2_baidu_page.png` | 任务2 有头模式访问百度首页的真实页面截图 | 图4 |
| `05_task3_compare.png` | 任务3 无头/有头模式运行输出与耗时对比 | 图5 |
| `06_task4_code.png` | 任务4 核心代码 `task4_screenshot_info.run()` | 图6 |
| `07_task4_result.png` | 任务4 运行输出：页面信息、选择器命中数量、截图尺寸 | 图7 |
| `08_baidu_full.png` | 任务4 百度首页整页截图（1280×768） | 图8 |
| `09_baidu_search_btn.png` | 任务4 搜索按钮元素截图（108×44） | 图9 |
| `10_task5_code.png` | 任务5 核心代码 `check_contexts()` | 图10 |
| `11_task5_result.png` | 任务5 运行输出：两个上下文的 Cookie 对比 | 图11 |
| `12_task6_code.png` | 任务6 核心代码 `parse_school()` 与 `collect_year()` | 图12 |
| `13_task6_result.png` | 任务6 运行输出：2026 主榜前 10 与核对结果 | 图13 |
| `14_shanghairanking_2026_top10.png` | 2026 主榜前 10 名数据表（由 CSV 渲染） | 图14 |
| `15_shanghairanking_2020_2026_top3.png` | 2020—2026 各年前三名对比表 | 图15 |
| `16_shanghairanking_2026_page.png` | 软科 2026 主榜页面真实截图 | 图16 |
| `17_output_files.png` | `output/` 结果文件清单与大小 | 图17 |
| `18_main_all.png` | `main.py` 一键运行汇总 | 图18 |

## 九、合规说明

- 百度首页仅用于演示浏览器启动、截图与 Cookie 隔离，不采集用户数据；
- 软科排名为公开数据，脚本按年度顺序逐页访问，未并发高频请求；采集结果仅用于课程实验；
- 运行日志与 CSV 中不含账号、密码等敏感信息。
