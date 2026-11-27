\# Lab1 不变量与边界值分析



\## 1. apply\_discount



\### 不变量

\- 原价不得小于 0，否则抛出 ValueError。

\- 折扣力度必须在 \[0, 0.30] 范围内。

\- 折后价等于 amount × (1 - rate)。

\- 返回值采用 ROUND\_HALF\_UP 保留两位小数。

\- 合法输入下，折后价非负且不大于原价。



\### 边界值



| 输入 amount | 输入 rate | 预期结果 |

|---|---|---|

| 100 | 0.20 | 80.00 |

| 100 | 0 | 100.00 |

| 100 | 0.30 | 70.00 |

| 100 | 0.31 | ValueError |

| 100 | -0.01 | ValueError |

| 0 | 0.20 | 0.00 |

| -1 | 0.20 | ValueError |

| 0.125 | 0 | 0.13 |



\## 2. calc\_tax



\### 不变量

\- 金额不得小于 0，否则抛出 ValueError。

\- general、agri、service 对应税率分别为 13%、9%、6%。

\- 税额等于金额乘以对应税率，保留两位小数。

\- 未知品类必须抛出 ValueError，错误信息包含 unknown category。

\- 品类名称区分大小写。



\### 边界值



| 输入 amount | 输入 category | 预期结果 |

|---|---|---|

| 100 | general | 13.00 |

| 100 | agri | 9.00 |

| 100 | service | 6.00 |

| 0 | general | 0.00 |

| -1 | general | ValueError |

| 100 | other | ValueError |

| 100 | General | ValueError |



\## 3. final\_price



\### 不变量

\- 必须先计算折后价，再对折后价计算税额。

\- 非会员最终价格等于折后价与税额之和。

\- 会员在含税总价基础上减 5 元。

\- 最终价格不得小于 0。

\- 返回值保留两位小数。



\### 边界值



| amount | rate | category | is\_member | 预期结果 |

|---|---|---|---|---|

| 100 | 0.20 | general | False | 90.40 |

| 100 | 0.20 | general | True | 85.40 |

| 1 | 0 | general | True | 0.00 |

| 0 | 0 | general | False | 0.00 |



\## 4. 规格约束



不添加库存判断、优惠券叠加、品类大小写自动转换等规格未定义的功能断言。

