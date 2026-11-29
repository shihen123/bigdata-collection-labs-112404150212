# 实验4 动态网页爬取

- 姓名：洪英杰
- 学号：112404150212
- 班级：软件工程1242班

## 一、实验目的与要求

**目的**

1. 理解动态网页的爬取流程；
2. 熟练使用 Selenium 自动化（基于 Edge 浏览器）的常用方法。

**要求**（任选其中之二，本实验两项都做了）

1. 自动打开百度首页，自动输入关键词，自动运行检索，给出检索结果；
2. 利用 Selenium 模拟鼠标翻页操作爬取软科中国排名网页 <https://www.shanghairanking.cn/rankings/bcur/2025>。

## 二、实验平台与环境

| 项目 | 内容 |
| --- | --- |
| 开发语言 | Python 3.10.8（`C:\Users\shihen\AppData\Local\Programs\Python\Python310\python.exe`） |
| 第三方库 | selenium 4.54.0（含 webdriver / Service / ActionChains / By / WebDriverWait） |
| 浏览器 | Microsoft Edge 158.0.4370.45 |
| 驱动 | msedgedriver 158.0.4370.45，路径 `D:/msedgedriver64/msedgedriver.exe` |
| 编辑器 | PyCharm |

## 三、项目结构

```
lab04/
├── main.py                     一键运行两个案例
├── driver_utils.py             create_driver()：Service 指定驱动、EdgeOptions 配置、反自动化检测
├── storage.py                  save_csv()：统一写 CSV
├── case1_baidu_search.py       案例1 百度检索自动化
├── case2_shanghairanking.py    案例2 软科排名模拟鼠标翻页爬取
├── make_shots.py               把代码/数据渲染成报告用截图
├── output/
│   ├── baidu_results.csv       8 条检索结果
│   └── shanghairanking.csv     589 条高校排名
├── images/                     报告证据截图（01~08）
├── requirements.txt
├── README.md
└── REPORT.md
```

## 四、运行方法

```bash
pip install -r requirements.txt      # 安装 selenium
python main.py                       # 依次运行两个案例
```

也可以单独运行 `case1_baidu_search.py` / `case2_shanghairanking.py`。
两个案例都会启动**有界面**的 Edge 窗口，可以看到自动化操作过程。

## 五、实验结果

| 案例 | 目标 | 结果 |
| --- | --- | --- |
| 案例1 百度检索 | baidu.com，关键词「大数据采集与处理」 | 解析到 8 条结果（已过滤推广链接），`output/baidu_results.csv` |
| 案例2 软科排名 | shanghairanking.cn 2025 中国大学排名 | 翻 20 页共 589 所高校，`output/shanghairanking.csv` |

`output/shanghairanking.csv` 字段：排名、学校名称、英文名称、办学标签、省市、类型、总分、办学层次。

## 六、关键实现

**1. 驱动与反自动化检测（`driver_utils.create_driver`）**

```python
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
service = Service(executable_path=DRIVER_PATH)
driver = webdriver.Edge(service=service, options=options)
driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument",
                       {"source": "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"})
```

**2. 百度检索（`case1_baidu_search.open_and_search`）**

```python
box = wait_visible(driver, (By.ID, "chat-textarea"))   # 显式等待输入框可见
box.click()
for ch in keyword:
    box.send_keys(ch)                                  # 逐字输入，模拟人工
box.send_keys(Keys.ENTER)                              # 回车提交
```

**3. 模拟鼠标翻页（`case2_shanghairanking.click_next_page`）**

```python
driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
ActionChains(driver).move_to_element(nxt).pause(0.3).click().perform()
WebDriverWait(driver, 20).until(
    lambda d: d.find_element(By.CSS_SELECTOR, ".ant-pagination-item-active").text.strip() == str(page + 1))
```

## 七、遇到的问题与解决

| 问题 | 原因 | 解决方法 |
| --- | --- | --- |
| `ElementNotInteractableException` | 百度首页改版，`input#kw` 已隐藏（0×0） | 改用可见的 `textarea#chat-textarea`，回车提交 |
| 弹出「百度安全验证」 | 被识别出 webdriver 自动化特征 | 加 `--disable-blink-features=AutomationControlled`、CDP 改 `navigator.webdriver`、改有界面运行 |
| selenium 装不上 | 默认 PyPI 源超时 | 换国内镜像 `mirrors.aliyun.com` |
| `SessionNotCreatedException` | 驱动与浏览器版本不一致 | 下载 158.0.4370.45 同版本 msedgedriver |
| 软科页面 requests 拿不到数据 | Vue 客户端渲染 | Selenium + 显式等待 `tbody tr` |
| 翻页后拿到上一页数据 | 表格异步刷新 | 等 `.ant-pagination-item-active` 页码变化 |

## 八、知识点

1. `webdriver.Edge(service=Service(...), options=Options())` 启动浏览器；
2. `By.ID` / `By.CSS_SELECTOR` 定位元素，`find_element` / `find_elements`；
3. 隐式等待 `implicitly_wait`、显式等待 `WebDriverWait + expected_conditions`、自定义条件等待；
4. `ActionChains` 模拟鼠标移动与点击，`execute_script` 执行滚动；
5. `Keys.ENTER` 模拟键盘回车；
6. `driver.save_screenshot()` 页面截图，`driver.quit()` 释放浏览器进程。
