"""实验 8：UI 脚本半成品。选择器必须来自 facts_ui.md（你自己 F12 看到的真实属性）。

跑之前：
    python server.py            # 终端 A
    python -m pytest -q tests/  # 终端 B
"""
import sys
from pathlib import Path

import pytest
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui_browser import launch  # noqa: E402  与 check_selectors.py 用同一套浏览器回落

BASE = "http://127.0.0.1:8010"


@pytest.fixture(scope="module")
def page():
    with sync_playwright() as p:
        b = launch(p)               # chrome → msedge → 内置 chromium，装了 Chrome 就不用下载
        pg = b.new_page()
        pg.goto(BASE, wait_until="load")
        yield pg
        b.close()


def test_login_success(page):
    page.fill("#username", "tester")
    page.fill("#password", "secret123")
    page.click("#login-btn")
    page.wait_for_selector('#login-msg[data-state="ok"]')
    assert "登录成功" in page.inner_text("#login-msg")


def test_login_short_username(page):
    # TODO: 用户名 2 位应提示"至少 3 位"
    pass
