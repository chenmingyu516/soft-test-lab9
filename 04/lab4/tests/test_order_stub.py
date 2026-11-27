"""Stub 版单测：自己写假实现，不依赖 unittest.mock，先把逻辑测对。"""
import pytest

from app.order.service import OrderError, OrderService


class StubInventory:
    """只要能被 service 调用即可，不关心内部实现"""

    def __init__(self, ok=True):
        self.ok = ok

    def reserve(self, sku, qty):
        return self.ok


class StubNotify:
    def __init__(self, fail=False):
        self.fail = fail
        self.sent = []

    def send(self, user_id, text):
        if self.fail:
            raise ConnectionError("boom")
        self.sent.append((user_id, text))
        return True


def test_place_order_success():
    svc = OrderService(StubInventory(True), StubNotify(False))
    r = svc.place_order("u1", "SKU-1", 2, 10.0)
    assert r == {"status": "created", "notified": True, "total": 20.0}


def test_out_of_stock():
    svc = OrderService(StubInventory(False), StubNotify(False))
    with pytest.raises(OrderError):
        svc.place_order("u1", "SKU-1", 1, 10.0)


def test_notify_failure_does_not_block_order():
    req = StubNotify(fail=True)
    svc = OrderService(StubInventory(True), req)
    r = svc.place_order("u1", "SKU-1", 1, 10.0)
    assert r["status"] == "created" and r["notified"] is False


def test_qty_must_be_positive():
    svc = OrderService(StubInventory(True), StubNotify(False))
    with pytest.raises(OrderError):
        svc.place_order("u1", "SKU-1", 0, 10.0)
