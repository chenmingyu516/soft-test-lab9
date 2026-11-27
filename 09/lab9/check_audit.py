#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""实验九验收器：审 AI 的三个文件，够不够、指不指得回规格。

用法：
    python check_audit.py --dir .          # 检查 audit_table.md / conclusion.md / ai_log.md
    python check_audit.py --self-test      # 用内置 pass/fail 样例验证验收器本身

口径（与任务包 README 一致，刻意做轻）：
  * 只查机械可判定项：12 行审计表、四类结论、依据可查、三个植入错误被找出、
    结论有数字与签名、AI 日志 ≥1 轮；
  * **不判对错**——判得准不准由教师看"学生结论 vs 我的判断"的差异，当面聊；
  * 只依赖标准库，学生机器直接跑。

退出码：0 = 达到 2 档及以上；1 = 未达标（缺项见输出）。
"""
import argparse
import os
import re
import sys
import tempfile

CORE = {
    "audit_table.md": "审计表（12 条逐条评）",
    "conclusion.md": "结论（采纳/修改/删除 + 不交给 AI 的三件事 + 签名）",
    "ai_log.md": "AI 对话记录（≥1 轮）",
}
OPTIONAL = {
    "reconciliation.md": "数字对账（加分项）",
    "compliance.md": "合规清单（加分项）",
}

# AI 在 12 条里"按习惯猜"的错，审计必须找出来
DEFECTS = [
    ("超纲字段 promo_code", [r"promo_code"]),
    ("金额 0.12 vs 0.13", [r"0\.12", r"0\.13"]),
    ("数量上限 99 被写成 100", [r"\b99\b", r"\b100\b"]),
]
KINDS = {
    "一致": [r"一致", r"正确", r"通过"],
    "漏": [r"漏", r"未覆盖", r"缺(少|失)?"],
    "超纲": [r"超纲", r"编造", r"臆想", r"规格(里|中)?没有", r"不存在(的)?字段"],
    "错": [r"错(误)?", r"不符", r"违反"],
}
EVIDENCE = [r"facts\.md", r"openapi", r"SPEC", r"run\.log", r"第\s*\d+\s*行", r"#/paths"]


def read(p):
    with open(p, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def rows_of(text):
    out = []
    for line in text.splitlines():
        s = line.strip()
        if not s.startswith("|") or re.match(r"^\|[\s:\-|]+\|$", s):
            continue
        out.append(s)
    return out


def hit(pats, text):
    return any(re.search(p, text, re.I) for p in pats)


def check_dir(d):
    res = []
    texts = {}
    for fn, desc in CORE.items():
        p = os.path.join(d, fn)
        ok = os.path.isfile(p) and os.path.getsize(p) > 0
        texts[fn] = read(p) if ok else ""
        res.append(("%s（%s）" % (fn, desc), ok, "存在" if ok else "缺文件或为空"))

    table = texts["audit_table.md"]
    rows = [r for r in rows_of(table) if not re.search(r"用例|^\|\s*#", r[:10])]
    res.append(("审计表 ≥12 行", len(rows) >= 12, "实际 %d 行" % len(rows)))
    for k, pats in KINDS.items():
        n = sum(1 for r in rows if hit(pats, r))
        res.append(("结论用到「%s」" % k, n >= 1, "%d 行" % n))
    ev = sum(1 for r in rows if hit(EVIDENCE, r))
    res.append(("每行有依据", bool(rows) and ev >= max(1, int(len(rows) * 0.8)),
                "%d/%d 行带依据" % (ev, len(rows))))

    found = 0
    for name, pats in DEFECTS:
        ok = all(hit([p], table) for p in pats)
        found += 1 if ok else 0
        res.append(("找出错误：%s" % name, ok, "已写进审计表" if ok else "没找到"))

    concl = texts["conclusion.md"]
    nums = re.findall(r"\d+", concl)
    res.append(("结论写了采纳/修改/删除的条数", len(nums) >= 2, "数字 %d 个" % len(nums)))
    sev = hit([r"最严重", r"最坏", r"后果"], concl)
    res.append(("结论指出最严重的一条", sev, "有" if sev else "缺"))
    noai = hit([r"不交给\s*AI", r"不能交给\s*AI", r"AI\s*不能替代"], concl)
    res.append(("写了不交给 AI 的判断", noai, "有" if noai else "缺"))
    sign = bool(re.search(r"\d{6,}", concl)) and hit([r"学号", r"签名", r"姓名", r"日期"], concl)
    res.append(("有签名（学号+日期）", sign, "有" if sign else "缺"))

    log = texts["ai_log.md"]
    rounds = len(re.findall(r"第\s*[一二三四五六七八九1-9]\s*轮", log))
    res.append(("AI 日志 ≥1 轮", rounds >= 1, "%d 轮" % rounds))

    extra = [fn for fn in OPTIONAL
             if os.path.isfile(os.path.join(d, fn)) and os.path.getsize(os.path.join(d, fn)) > 0]
    res.append(("加分项（对账 / 合规清单）", bool(extra), "、".join(extra) or "未交"))

    fail = [r for r in res if not r[1]]
    core_fail = [r for r in fail if not r[0].startswith("加分项")]
    hard = [r for r in res if r[0].startswith(("审计表 ≥12", "每行有依据", "找出错误：", "有签名"))]
    hard_ok = all(ok for _, ok, _ in hard)

    if hard_ok and not core_fail:
        grade = 3 if extra else 2
    elif found >= 2 and len(rows) >= 12:
        grade = 1 if core_fail else 2
    elif texts["audit_table.md"].strip() or texts["conclusion.md"].strip():
        grade = 1
    else:
        grade = 0
    return res, fail, grade


def render(res, fail, grade, where):
    print("=== 实验九验收（%s）" % where)
    for name, ok, note in res:
        print("  [%s] %s —— %s" % ("PASS" if ok else "FAIL", name, note))
    print("\n通过 %d / %d 项" % (len(res) - len(fail), len(res)))
    if fail:
        print("要补：")
        for name, _, note in fail:
            print("  - %s（%s）" % (name, note))
    print("结构自检建议档位：%d 档（0 抄答案/没跑 · 1 无依据 · 2 审完有依据 · 3 再加对账或合规）" % grade)


SAMPLE_PASS = {
    "audit_table.md": """| # | 用例 | 结论 | 依据 | 处理 |
|---|---|---|---|---|
| 1 | 正常下单 399 | 一致 | facts.md 第 3 行 | 采纳 |
| 2 | quantity=0 | 一致 | openapi 约束 | 采纳 |
| 3 | quantity=100 | 错 | facts.md 第 6 行：上限 99 | 改成 400 |
| 4 | 下架商品 | 一致 | facts.md 第 8 行 | 采纳 |
| 5 | 库存 0 | 一致 | facts.md 第 9 行 | 采纳 |
| 6 | 商品不存在 | 一致 | openapi 404 | 采纳 |
| 7 | promo_code 字段 | 超纲 | openapi 无此字段 | 删除 |
| 8 | amount=0.12 | 错 | SPEC 第 3 条：应为 0.13 | 改断言+登记缺陷 |
| 9 | status=on | 一致 | facts.md 第 11 行 | 采纳 |
| 10 | status=bad | 一致 | openapi 枚举 | 采纳 |
| 11 | quantity 字符串 | 一致 | facts.md 第 6 行 | 采纳 |
| 12 | quantity=99 | 一致 | facts.md 第 6 行 | 采纳 |
""",
    "conclusion.md": """采纳 9 条、修改 2 条、删除 1 条。
最严重的是第 8 条：AI 把 0.125 算成 0.12，按它的来会漏掉真实缺陷，上线后对账差钱。
有三件事我不交给 AI：发布决策（它不知道库存口径）、成绩评定（要负责）、安全结论（没有依据）。
学号 2023123456 姓名 张三 2026-11-20
""",
    "ai_log.md": """## 第 1 轮
我的提示词：按 facts.md 生成下单接口断言
AI 原始输出：（粘贴）
我改了什么、为什么：删掉 promo_code，规格里没有
""",
    "reconciliation.md": "覆盖率 97.4%、归因 20 条、臆想率 16.7%（对账用）\n",
}

SAMPLE_FAIL = {
    "audit_table.md": "| 用例 | 结论 |\n|---|---|\n| 1 | 对 |\n",
    "conclusion.md": "AI 写得挺好。\n",
    "ai_log.md": "问了一下 AI。\n",
}


def self_test():
    ok = True
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, "pass")
        os.makedirs(d)
        for k, v in SAMPLE_PASS.items():
            open(os.path.join(d, k), "w", encoding="utf-8").write(v)
        res, fail, g = check_dir(d)
        render(res, fail, g, "内置 pass 样例")
        if g < 3 or fail:
            ok = False
            print("!! pass 样例未达 3 档")
    with tempfile.TemporaryDirectory() as td:
        d = os.path.join(td, "fail")
        os.makedirs(d)
        for k, v in SAMPLE_FAIL.items():
            open(os.path.join(d, k), "w", encoding="utf-8").write(v)
        res, fail, g = check_dir(d)
        render(res, fail, g, "内置 fail 样例")
        if g > 1:
            ok = False
            print("!! fail 样例档位过高")
    print("\n自检：%s" % ("可用（pass=3 档 / fail≤1 档）" if ok else "口径有问题"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="实验九验收器")
    ap.add_argument("--dir", default=".")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        sys.exit(self_test())
    res, fail, g = check_dir(a.dir)
    render(res, fail, g, os.path.abspath(a.dir))
    sys.exit(0 if g >= 2 and not fail else 1)


if __name__ == "__main__":
    main()
