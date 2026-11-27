# 实验 5 任务包｜接口测试（规格先行）

1. 启动被测接口：`python app/api.py`（只监听 127.0.0.1:5050，端口被占改 `app/api.py` 末尾的 port）
2. 先读 `openapi.json`，手工建 `facts.md`（字段/类型/必填/枚举/范围，>=12 行）
3. 再让 AI **只依据 facts.md** 生成用例与断言，写进 `tests/test_api.py`
4. 跑 `python -m pytest -q tests/`，记录输出到 `run.log`

## 注意
- 接口里有 **1 个按规格实现不了的缺陷**，写对断言就能抓到。抓不到不等于没有。
- 断言只有状态码 200 = 1 档。
- `quantity` 的合法范围、`status` 的枚举、`amount` 的计算方式都在 openapi 里，别猜。
