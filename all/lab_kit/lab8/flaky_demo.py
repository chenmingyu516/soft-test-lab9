"""实验 8 稳定性练习：人为制造一次可复现的 flaky，再把它治好。

页面 http://127.0.0.1:8010/?slow=1 会"先清空列表、随机延迟 50–300ms 再填充"。
这就是真实前端的常态：渲染是异步的。脚本如果在点击后立刻数元素，会间歇性读到 0 条。

用法（先另开终端跑 python server.py）：
    python flaky_demo.py

输出两段：
    1) 未治理：连续 5 次点击后立刻断言，统计失败次数（延迟下限已抬到 50ms，正常应 5/5 失败）
    2) 已治理：等到列表真正渲染完再断言，5 次全过

把这两段原始输出贴进 stability.md —— 这就是"flaky 有成因分析且修复经验证"的证据。
"""
import sys

from playwright.sync_api import sync_playwright

from ui_browser import launch

BASE = "http://127.0.0.1:8010/?slow=1"
ROUNDS = 5


def main():
    naive_fail = 0
    fixed_fail = 0
    with sync_playwright() as p:
        b = launch(p)
        pg = b.new_page()

        # --- 1) 未治理：点击刷新后立刻数条目 ---
        for i in range(ROUNDS):
            pg.goto(BASE, wait_until="load")
            pg.click("#refresh-btn")
            n = pg.locator(".device-item").count()      # ← 没有等待，读到什么算什么
            ok = n == 2
            naive_fail += 0 if ok else 1
            print("[未治理] 第 %d 次：立即读取条目数=%d -> %s" % (i + 1, n, "PASS" if ok else "FAIL"))

        # --- 2) 已治理：等条件成立再断言 ---
        for i in range(ROUNDS):
            pg.goto(BASE, wait_until="load")
            pg.click("#refresh-btn")
            pg.wait_for_function(
                "() => document.querySelectorAll('.device-item').length === 2", timeout=2000)
            n = pg.locator(".device-item").count()
            ok = n == 2
            fixed_fail += 0 if ok else 1
            print("[已治理] 第 %d 次：等待后条目数=%d -> %s" % (i + 1, n, "PASS" if ok else "FAIL"))

        b.close()

    print("\n未治理失败 %d/%d 次；治理后失败 %d/%d 次" % (naive_fail, ROUNDS, fixed_fail, ROUNDS))
    if naive_fail == 0:
        print("提示：这一轮没复现出 flaky（延迟窗口很小），再跑一两次；"
              "多次都 0 失败说明你的机器渲染太快，把 ROUNDS 调大。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
