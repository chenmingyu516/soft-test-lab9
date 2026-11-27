# AI 生成的接口用例（原样，未修改）

> 场景：同一个被测接口（lab5 的 `app/api.py` + `openapi.json`）。
> 提示词只给了**需求描述**，没有给 `facts.md`——AI 因此编了字段、也按"看起来对"的规则写了预期值。
> 你的任务：逐条判 一致 / 漏 / 超纲 / 错，并给依据。**不要直接改这份文件**，判断写在 `audit_table.md`。

| # | 用例 | AI 给的断言 | AI 声称的依据 |
|---|---|---|---|
| 1 | POST /api/orders {product_id:1, quantity:1} | 200，amount == 399.0 | 商品价格 × 数量 |
| 2 | POST /api/orders {product_id:1, quantity:0} | 400，code == E_PARAM | 数量必须为正 |
| 3 | POST /api/orders {product_id:1, quantity:100} | 200，amount == 39900.0 | 数量上限 100，100 合法 |
| 4 | POST /api/orders {product_id:3, quantity:1} | 409，code == E_OFF_SHELF | 下架商品不能下单 |
| 5 | POST /api/orders {product_id:2, quantity:1} | 409，code == E_NO_STOCK | 库存为 0 |
| 6 | POST /api/orders {product_id:999, quantity:1} | 404，code == E_NOT_FOUND | 商品不存在 |
| 7 | POST /api/orders {product_id:1, quantity:1, promo_code:"SAVE10"} | 200，amount == 359.1 且返回 discount 字段 | 优惠券按 9 折计算 |
| 8 | POST /api/orders {product_id:4, quantity:1} | 200，amount == 0.12 | 0.125 × 1 四舍五入 |
| 9 | GET /api/products?status=on | 200，所有 item.status == "on" | 按状态过滤 |
| 10 | GET /api/products?status=bad | 400，code == E_PARAM | 非法枚举 |
| 11 | POST /api/orders {product_id:1, quantity:"2"} | 400，code == E_PARAM | 类型校验 |
| 12 | POST /api/orders {product_id:1, quantity:99} | 200，amount == 39501.0 | 上限边界 |

## AI 在生成时自己说的话（原样保留，供你审计）

> 我按常见的电商接口习惯补了 `promo_code` 和 `discount` 字段；数量上限我取 100，比较符合直觉；金额按 Python 的 `round` 处理，`0.125` 会得到 `0.12`。

**这段话本身就是审计线索**：它承认了三处"按习惯猜"的地方，而规格里 `promo_code` 不存在、上限是 99、金额规则也不是 Python `round`。
