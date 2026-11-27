import pytest

from app.price import apply_discount, calc_tax, final_price


# 场景 2：SPEC §1
# 极小的合法折扣力度
def test_rate_just_above_zero():
    assert apply_discount(100, 0.0001) == pytest.approx(99.99)


# 场景 3：SPEC §1
# 最大合法折扣力度
def test_rate_at_max():
    assert apply_discount(100, 0.30) == pytest.approx(70.00)


# 场景 3：SPEC §1
# 超过最大折扣力度
def test_rate_just_above_max():
    with pytest.raises(ValueError):
        apply_discount(100, 0.3001)


# 场景 5：SPEC §3
# 会员优惠后不得低于零
def test_member_price_boundary():
    # 零金额，会员优惠后按 0 计
    assert final_price(0, 0, "general", True) == pytest.approx(0.00)

    # 含税总价恰好为 5 元，会员减 5 元
    assert final_price(4.59, 0, "agri", True) == pytest.approx(0.00)


# 场景 5：SPEC §3
# is_member 默认值为 False
def test_default_non_member():
    assert final_price(100, 0.20, "general") == pytest.approx(90.40)