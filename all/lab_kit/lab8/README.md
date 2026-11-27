# 实验 8 任务包｜UI 自动化与"臆想率"

1. 起被测站点：`python server.py`（只监听 127.0.0.1:8010），浏览器打开看到"设备管理"页。
2. F12 采集事实表 `facts_ui.md`（>=10 行：元素用途 / 定位方式 / 真实属性 / 是否稳定）。
3. 让 AI 只依据事实表写脚本，写进 `tests/test_ui.py`。
4. 跑 `python -m pytest -q tests/`，再跑 `python check_selectors.py tests/test_ui.py` 算臆想率。

## 浏览器怎么来（不需要 150MB 下载）

脚本 `ui_browser.py` 会依次尝试：**本机 Google Chrome → 本机 Microsoft Edge → 内置 Chromium**。
只要你机器上装了 Chrome 或 Edge，就不需要 `playwright install chromium`。

三层口径：
1. **主路径（>95%）**：有 Chrome 或 Edge，什么都不用装；
2. **自助兜底**：都没有但能联网 → `python -m playwright install chromium`（约 150MB，可续传）；
3. **人工兜底**：无 Chrome/Edge 且不能联网 → 找任课教师/助教要离线包，解压到
   macOS `~/Library/Caches/ms-playwright`、Windows `%USERPROFILE%\AppData\Local\ms-playwright`。
   离线包约 150MB，作业附件（单文件 ≤8MB）放不下，走网盘或实验室拷贝。

## 稳定性练习（可复现的竞态）

`http://127.0.0.1:8010/?slow=1` 会把列表渲染改成异步（随机延迟 50–300ms，保证未治理时必失败）。
先跑 `python flaky_demo.py` 看"不等待必失败、等待后必通过"，再把这条竞态搬进你自己的用例。

## 判分口径（与手册第十章的 0–3 档一致，不另设标准）

| 档 | 要求 |
|---|---|
| 3 | 事实表 ≥10 行；臆想率 0%；稳定性治理有"治理前失败次数 vs 治理后 5 次全过"的对比；能说出该页面不易 flaky 的原因或你注入的竞态 |
| 2 | 臆想率 ≤20%；`data-state` 用于断言；显式等待替代固定睡眠；fixture 已从 module 级改为函数级 |
| 1 | 脚本能跑通，但仍有臆想选择器或只匹配文案 |
| 0 | 臆想率 >20%，或用了 `time.sleep` 硬等，或改了 `site/` 下的页面 |

臆想率的统计口径以 `check_selectors.py` 输出为准（AST 解析，只数选择器位上的字符串）。
