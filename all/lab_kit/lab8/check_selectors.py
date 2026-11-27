"""实验 8 工具：统计 AI 生成脚本里的选择器，并校验它们在真实 DOM 里是否存在。

用法：
    python check_selectors.py tests/test_ui.py

做法：用 **AST** 解析测试文件（不是正则），只取"选择器参数"位置上的字符串常量——
即 `page.locator("#x")`、`page.wait_for_selector("#x")`、`page.fill("#x", "值")` 的**第一个**参数。
`fill` 的第二个参数（输入值）、`expect(...)` 里的文本断言都不会被误当成选择器。

逐条到本地页面 http://127.0.0.1:8010 里查（Playwright 驱动本机 Chrome/Edge，缺了才回落内置）。
输出：总数 / 存在数 / 臆想率，以及每条臆想选择器的行号。

注意：`get_by_role/get_by_text/get_by_label` 这类"语义定位"不含 CSS 选择器字符串，
不在本工具统计范围内；用它们时请在报告里单独说明（本工具只做 CSS/XPath 选择器的
存在性核查，这是本节"臆想率"的口径）。
"""
import ast
import re
import sys

from playwright.sync_api import sync_playwright

from ui_browser import launch

# 这些方法的第一个位置参数是"选择器"
ALLOW_PSEUDO = {"nth-child", "nth-of-type", "first-child", "last-child", "has-text",
                "text", "has", "visible", "hidden", "enabled", "disabled", "checked"}
SELECTOR_FIRST_ARG = {
    "locator", "frame_locator",
    "fill", "click", "dblclick", "hover", "tap", "focus",
    "wait_for_selector", "query_selector", "query_selector_all",
    "inner_text", "inner_html", "text_content",
    "is_visible", "is_hidden", "is_enabled", "is_disabled", "is_checked",
    "check", "uncheck", "set_checked", "select_option",
    "input_value", "get_attribute",
}
URL = "http://127.0.0.1:8010"


def _const_str(node):
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else None


def selectors(path):
    """返回 [(行号, 选择器)]，按出现顺序去重（同一选择器只留首次出现）。"""
    tree = ast.parse(open(path, encoding="utf-8").read(), filename=path)
    seen, out = set(), []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        func = node.func
        name = getattr(func, "attr", None) or getattr(func, "id", None)
        if name not in SELECTOR_FIRST_ARG or not node.args:
            continue
        # page.fill("#x", "值") → 第一个参数是选择器
        # page.locator("#x").fill("值") → 第一个参数是"值"，选择器已由内层 locator 记过
        recv = func.value
        if isinstance(recv, ast.Call):
            inner = getattr(recv.func, "attr", None) or getattr(recv.func, "id", None)
            if inner in {"locator", "frame_locator", "get_by_role", "get_by_text",
                         "get_by_label", "get_by_placeholder", "get_by_test_id"}:
                continue
        s = _const_str(node.args[0])
        if not s or s in seen:
            continue
        seen.add(s)
        out.append((node.lineno, s))
    return out


def main():
    if len(sys.argv) < 2:
        print("用法: python check_selectors.py tests/test_ui.py")
        return 2
    sels = selectors(sys.argv[1])
    if not sels:
        print("未找到选择器：检查脚本里是否用了 locator/fill/click/wait_for_selector 等定位调用")
        return 2
    missing = []
    conditional = []
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page()
        pg.goto(URL, wait_until="load")
        for line, s in sels:
            try:
                n = pg.locator(s).count()
            except Exception:          # 选择器语法本身就错（写不出来）→ 也算臆想
                n = 0
            if n == 0:
                # 带属性/伪类条件的（如 #msg[data-state="ok"]）初始态可能不成立，
                # 用去掉条件后的基选择器复核：基元素存在 **且属性值真的出现在页面源码里**
                # 才算"条件型"；编造的属性值（data-state="NOPE"）一律按臆想计。
                base = re.sub(r"\[[^\]]*\]|:(?!:)[a-zA-Z-]+(\([^)]*\))?", "", s).strip()
                try:
                    base_ok = bool(base) and base != s and pg.locator(base).count() > 0
                except Exception:  # noqa: BLE001
                    base_ok = False
                # 条件型必须逐条可核：属性值要出现在源码里（带不带引号都要认），
                # 只写属性名要确认基元素真有这个属性，伪类只放行常见的那几个。
                cond_ok = base_ok
                src = pg.content() if base_ok else ""
                for name, v1, v2, v3 in re.findall(
                        r"\[\s*([\w-]+)\s*(?:=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\]\s]+)))?\s*\]", s):
                    val = v1 or v2 or v3
                    if val:
                        if val not in src:
                            cond_ok = False
                    else:
                        try:
                            if not pg.eval_on_selector(base, "(el, n) => el.hasAttribute(n)", name):
                                cond_ok = False
                        except Exception:  # noqa: BLE001
                            cond_ok = False
                for pseudo in re.findall(r":(?!:)([\w-]+)", s):
                    if pseudo not in ALLOW_PSEUDO:
                        cond_ok = False
                if cond_ok and base_ok:
                    conditional.append((line, s, base))
                else:
                    missing.append((line, s))
        b.close()
    total = len(sels)
    print("选择器总数=%d 存在=%d 条件型=%d 臆想=%d 臆想率=%.1f%%"
          % (total, total - len(missing) - len(conditional), len(conditional),
             len(missing), 100.0 * len(missing) / total))
    for line, s, base in conditional:
        print("  [条件型] 第 %d 行  %s（基元素 %s 存在，初始态条件不成立，不算臆想）" % (line, s, base))
    for line, s in missing:
        print("  [臆想] 第 %d 行  %s" % (line, s))
    if missing:
        print("\n臆想率 >20% 视为脚本与真实页面脱节：回页面 F12 核对 data-* 属性后重写。")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
