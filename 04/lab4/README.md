# 实验 4 任务包｜Stub 与 Mock、集成策略

- `app/order/clients.py` 外部依赖（库存、短信）
- `app/order/service.py` 被测业务（**不要改**）
- `tests/test_order_stub.py` Stub 版（已给 4 条，你要补到 >= 6 条并含失败路径）
- `tests/test_order_mock.py` Mock 版（含一条反面例子，你要说明它错在哪）
- `app/integration_demo/` 三模块小系统，含 1 处缺陷，用于三策略对比

## 达标线
- 单测不连真实外部服务
- Mock 断言到调用次数与参数
- `overmock.md` 至少 2 条过度 Mock，并给出改法
- 三策略对比表的"缺陷最早发现层级"来自你实跑，不是抄书
