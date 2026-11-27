"""实验 5：接口断言脚本（半成品，请补到 >= 12 条）

规则：
- 只断言 openapi.json 里有的字段；出现规格外字段 = 你自己超纲
- 每条失败必须能归因到 用例 / 系统 / 环境 三类之一
"""
import pytest
import requests

BASE = "http://127.0.0.1:5050"


@pytest.fixture(autouse=True)
def _reset_server_state():
    """每条用例前把服务端库存/订单复位。

    被测服务是模块级全局状态：下单会扣库存且重启才恢复。不复位的话，
    跑到第 13 条用例库存就光了，后面全是伪 409 —— 你会把它误判成"系统缺陷"。
    """
    try:
        requests.post(BASE + "/api/_reset", timeout=5)
    except requests.RequestException as e:  # 服务没起，让用例自己失败得更清楚
        pytest.fail("被测服务未启动或 5050 不可达：%s" % e)


def test_list_products_ok():
    r = requests.get(BASE + "/api/products", timeout=5)
    assert r.status_code == 200
    body = r.json()
    assert "total" in body and "items" in body
    assert body["total"] == len(body["items"])


def test_product_detail_404():
    r = requests.get(BASE + "/api/products/999", timeout=5)
    assert r.status_code == 404
    assert r.json()["code"] == "E_NOT_FOUND"


def test_create_order_happy_path():
    r = requests.post(BASE + "/api/orders", json={"product_id": 1, "quantity": 1}, timeout=5)
    assert r.status_code == 200
    o = r.json()
    # TODO: 校验 state、amount 计算、order_id 可用 /api/orders/{id} 回查
    assert o["state"] == "created"
