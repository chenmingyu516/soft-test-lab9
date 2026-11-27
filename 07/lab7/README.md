# 实验 7 任务包｜缺陷—回归—报告闭环

- `app/bank.py` 至少 5 个缺陷，**代码里没有任何位置标注**（评的就是你能不能自己发现；报告里写清你是靠哪条用例发现的）
- `SPEC.md` 唯一规格
- `tests/test_bank.py` 现有 5 条测试，当前 **4 失败 / 1 通过**（通过的是 `test_seq_unique`，不是环境坏了）→ 你的缺陷来源
- `WORKFLOW.md` 状态流转与证据要求
- `defects/BUG-01.template.md` 缺陷单模板

## 顺序
1. `python -m pytest -q` 看失败 → 写 3 张缺陷单
2. `git checkout -b fix/BUG-01` 只修 BUG-01 → 提交 → 验证 → 关闭（BUG-02/03 只到"已指派"，理由写进缺陷单与发布建议）
3. 选回归集 → 写 `report.md` → 给 Go / Conditional Go / No-Go

## 硬规则
- 不许改测试断言让它变绿。只修 BUG-01 的话，`test_deposit_rounding` 应变绿，**其余 3 条仍失败是预期**（写进遗留缺陷清单）
- 修 `BUG-01` 时只约束三点：符合 `SPEC.md` 的舍入规定、不改 `tests/` 断言、修完只多绿那一条。
  用什么方式修由你定（换数值表示还是别的），理由写进报告
- 不许在 `fix/` 之外的分支改 `bank.py`，也不许 `git stash` / 手工拷贝把缺陷抹掉再提交
- 回归集要写"为什么不选另一些用例"
