"""实验 8：选一个能用的浏览器启动（避免 150MB 下载）。

优先用你机器上已装的 Chrome / Edge（playwright 可以直接驱动，无需下载），
都没有时才回落到 `python -m playwright install chromium` 装的内置 Chromium。
"""
from playwright.sync_api import sync_playwright  # noqa: F401  (供调用方使用)


def launch(p, headless=True):
    tried = []
    for ch in ("chrome", "msedge"):
        try:
            return p.chromium.launch(headless=headless, channel=ch)
        except Exception as e:  # noqa: BLE001
            tried.append("%s: %s" % (ch, str(e).splitlines()[0][:90]))
    try:
        return p.chromium.launch(headless=headless)
    except Exception as e:  # noqa: BLE001
        tried.append("内置 chromium: %s" % str(e).splitlines()[0][:90])
    raise RuntimeError(
        "找不到可用浏览器，三种都失败：\n  " + "\n  ".join(tried) +
        "\n修复（任选其一）：\n"
        "  1) 安装 Google Chrome 或 Microsoft Edge 后重跑；\n"
        "  2) 执行 python -m playwright install chromium（约 150MB）"
    )
