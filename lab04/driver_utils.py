# -*- coding: utf-8 -*-
"""实验4 动态网页爬取 —— Edge 浏览器驱动封装

把「启动 Edge」「等待元素」「截图」这几件两个案例都要做的事抽出来，
案例代码只关注自动化操作与数据解析。

驱动版本：Edge 158.0.4370.45 对应 msedgedriver 158.0.4370.45
驱动路径：D:/msedgedriver64/msedgedriver.exe（与实验指导书一致）
"""

from __future__ import annotations

import os
import time

from selenium import webdriver
from selenium.webdriver.edge.options import Options
from selenium.webdriver.edge.service import Service
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# 实验指导书给出的驱动路径，换机器时改这里或设置环境变量 MSEDGEDRIVER
DRIVER_PATH = os.environ.get("MSEDGEDRIVER", r"D:\msedgedriver64\msedgedriver.exe")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "images")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

# 显式等待默认超时（秒）
DEFAULT_TIMEOUT = 20
# 隐式等待：find_element 找不到时最多等 10 秒
IMPLICIT_WAIT = 10

# 关闭 webdriver 自动化特征，避免目标站点弹出「安全验证」
_ANTI_DETECT_JS = "Object.defineProperty(navigator,'webdriver',{get:()=>undefined})"


def create_driver(headless: bool = False, maximize: bool = True):
    """创建并返回一个 Edge 浏览器对象（webdriver.Edge）。

    参数
        headless  是否无头运行。实验要求观察自动化过程，默认可见窗口。
        maximize  是否最大化窗口，截图更完整。
    """
    options = Options()
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1400,900")
    options.add_argument("--no-first-run")
    options.add_argument("--no-default-browser-check")
    options.add_argument("--disable-session-crashed-bubble")
    # 关键：去掉 AutomationControlled 特征，否则百度会判定为机器人并弹安全验证
    options.add_argument("--disable-blink-features=AutomationControlled")
    # 去掉「Microsoft Edge 正受到自动测试软件的控制」提示条，并关闭无关日志
    options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
    options.add_experimental_option("useAutomationExtension", False)
    if headless:
        options.add_argument("--headless=new")

    service = Service(executable_path=DRIVER_PATH)   # 指定 msedgedriver 驱动路径
    driver = webdriver.Edge(service=service, options=options)
    driver.implicitly_wait(IMPLICIT_WAIT)            # 隐式等待

    # 注入脚本：把 navigator.webdriver 改为 undefined，进一步降低被识别概率
    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {"source": _ANTI_DETECT_JS})

    if maximize:
        driver.maximize_window()
    return driver


def wait_presence(driver, locator, timeout: int = DEFAULT_TIMEOUT):
    """显式等待：直到元素出现在 DOM 中（不要求可见），返回该元素。"""
    return WebDriverWait(driver, timeout).until(EC.presence_of_element_located(locator))


def wait_visible(driver, locator, timeout: int = DEFAULT_TIMEOUT):
    """显式等待：直到元素可见且可交互，返回该元素。"""
    return WebDriverWait(driver, timeout).until(EC.visibility_of_element_located(locator))


def wait_count(driver, locator, count: int = 1, timeout: int = DEFAULT_TIMEOUT):
    """显式等待：直到匹配 locator 的元素至少有 count 个，返回元素列表。"""
    return WebDriverWait(driver, timeout).until(
        lambda d: d.find_elements(*locator) if len(d.find_elements(*locator)) >= count else False
    )


def shot(driver, filename: str) -> str:
    """把当前页面截图保存到 images/ 目录，返回文件路径。"""
    os.makedirs(IMAGE_DIR, exist_ok=True)
    path = os.path.join(IMAGE_DIR, filename)
    driver.save_screenshot(path)
    print(f"   截图已保存 -> {os.path.basename(path)}")
    return path


def elapsed(start: float) -> str:
    """返回从 start 到此刻的耗时描述，用于统计运行时刻。"""
    return f"{time.time() - start:.1f} 秒"
