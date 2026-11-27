"""Mock 版：验证交互（调用次数与参数），并给出你识别出的"过度 Mock"。"""
from unittest.mock import Mock

from app.order.service import OrderService


def test_notify_called_once_with_amount():
    inv = Mock()
    inv.reserve.return_value = True
    notify = Mock()
    svc = OrderService(inv, notify)

    svc.place_order("u9", "SKU-2", 3, 5.5)

    inv.reserve.assert_called_once_with("SKU-2", 3)
    notify.send.assert_called_once()
    args, kwargs = notify.send.call_args
    assert args[0] == "u9"
    assert "16.50" in args[1]


def test_overmocked_example_documented():
    """这条不是有效测试，是反面例子：把被测对象自己 mock 掉，等于什么都没测。
    请在你的 overmock.md 里解释它错在哪，并写一条正确版本。
    """
    svc = Mock()
    svc.place_order.return_value = {"status": "created"}
    assert svc.place_order("u1", "S", 1, 1.0)["status"] == "created"
