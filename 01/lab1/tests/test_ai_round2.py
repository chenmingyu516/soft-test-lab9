
import pytest

from app.price import apply_discount, calc_tax, final_price


# AI-ROUND2-01
# SPEC §1：验证接近最大折扣上限的合法输入
def test_discount_just_below_max():
    assert apply_discount(100, 0.2999) == pytest.approx(70.01)


# AI-ROUND2-02
# SPEC §1：验证 ROUND_HALF_UP 的另一个半入边界
def test_round_half_up_1005():
    assert apply_discount(1.005, 0) == pytest.approx(1.01)


# AI-ROUND2-03
# SPEC §2：验证税额保留两位小数
def test_tax_rounding():
    assert calc_tax(0.04, "general") == pytest.approx(0.01)


# AI-ROUND2-04
# SPEC §3：会员优惠后恰好达到 0 元
def test_member_exactly_five_yuan():
    # 4.59 + round(4.59 * 0.09, 2)
    # = 4.59 + 0.41 = 5.00
    # 会员减 5 元，最终为 0 元
    assert final_price(4.59, 0, "agri", True) == pytest.approx(0.00)


# AI-ROUND2-05
# SPEC §3：先折扣，再对折后金额计税
def test_discount_then_tax_with_rounding():
    # 折后价：0.04 * (1 - 0.11) = 0.0356 -> 0.04
    # 税额：0.04 * 0.13 = 0.0052 -> 0.01
    # 最终价格：0.04 + 0.01 = 0.05
    assert final_price(0.04, 0.11, "general", False) == pytest.approx(0.05)
