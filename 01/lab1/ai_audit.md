\# AI 测试用例审计记录



\## 1. 测试运行结果



执行命令：



`python -m pytest -v tests/test\_ai.py`



实际结果：3 failed, 3 passed。



\## 2. 逐条审计



| 编号 | AI 的用例（摘要） | 判定 | 理由 | 规格依据 |

|---|---|---|---|---|

| AI-01 | 假设 General 与 general 等价，预期返回 13.00 | 剔除 | SPEC 明确规定品类名称区分大小写，General 属于未知品类，必须抛出 ValueError | SPEC §4 |

| AI-02 | 使用 coupon=5 参数叠加优惠券 | 剔除 | 规格没有定义优惠券叠加，且 final\_price 不支持 coupon 参数 | SPEC §4 |

| AI-03 | 使用 == 精确比较浮点数 | 修改 | 浮点运算存在精度误差，应使用 pytest.approx，并根据规格给出预期值 | SPEC §1 |



\## 3. 修正后的断言



\### AI-01 修正



```python

with pytest.raises(ValueError, match="unknown category"):

&#x20;   calc\_tax(100, "General")

```



\### AI-02 处理



删除优惠券叠加测试，不为规格未定义的行为添加断言。



\### AI-03 修正



```python

assert apply\_discount(0.1, 0.1) == pytest.approx(0.09)

```



\## 4. 审计结论



本次 AI 候选测试出现两条规格幻觉和一条浮点比较错误。



AI-01 和 AI-02 属于规格理解错误，AI-03 属于测试断言方法错误。



审计表明，AI 生成的测试不能直接采用，必须依据 SPEC.md 核对输入、预期结果和断言方式。


## 5. 第二轮边界测试审计

运行命令：
`python -m pytest -v tests/test_ai_round2.py`

运行结果：5 passed, 0 failed。

| 编号 | AI 的用例（摘要） | 判定 | 理由 | 规格依据 |
|---|---|---|---|---|
| AI-04 | rate=0.2999 | 保留 | 验证最大折扣上限附近的合法输入 | SPEC §1 |
| AI-05 | amount=1.005 | 保留 | 验证 ROUND_HALF_UP 舍入 | SPEC §1 |
| AI-06 | calc_tax(0.04, "general") | 保留 | 验证税额保留两位小数，但不推断具体舍入模式 | SPEC §2 |
| AI-07 | 会员优惠后恰好为零 | 保留 | 验证会员减 5 元后的零下限 | SPEC §3 |
| AI-08 | 小金额折扣后计税 | 保留 | 验证计算顺序和中间结果舍入 | SPEC §3 |

审计结论：
第二轮的 5 条边界测试全部通过。特别是第五条能够区分先折扣再计税与先计税再折扣的错误实现。对于税额舍入模式，规格没有明确指定 ROUND_HALF_UP，因此不将其作为额外断言条件。
