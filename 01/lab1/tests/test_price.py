
"""实验 1：单元测试与覆盖率"""
import pytest

from app.price import apply_discount, calc_tax, final_price


class TestApplyDiscount:

    def test_regular(self):
        # 100 元打 10% 折，折后价为 90 元
        assert apply_discount(100, 0.10) == pytest.approx(90.00)

    def test_boundary_rate_zero(self):
        # 折扣力度为 0，价格不变
        assert apply_discount(100, 0) == pytest.approx(100.00)

    def test_boundary_rate_max(self):
        # 最大合法折扣力度为 0.30
        assert apply_discount(100, 0.30) == pytest.approx(70.00)

    def test_invalid_rate_over_max(self):
        # 折扣力度超过 0.30，必须抛出 ValueError
        with pytest.raises(ValueError):
            apply_discount(100, 0.31)

    def test_invalid_amount_negative(self):
        # 负数金额必须抛出 ValueError
        with pytest.raises(ValueError):
            apply_discount(-1, 0.10)

    def test_rounding_half_up(self):
        # ROUND_HALF_UP：0.125 应舍入为 0.13
        assert apply_discount(0.125, 0) == pytest.approx(0.13)


class TestCalcTax:

    def test_general(self):
        # general 税率为 13%
        assert calc_tax(100, "general") == pytest.approx(13.00)

    def test_agri(self):
        # agri 税率为 9%
        assert calc_tax(100, "agri") == pytest.approx(9.00)

    def test_service(self):
        # service 税率为 6%
        assert calc_tax(100, "service") == pytest.approx(6.00)
    def test_negative_amount(self):
        # calc_tax 的负数金额必须抛出 ValueError
        with pytest.raises(ValueError):
            calc_tax(-1, "general")
    def test_unknown_category(self):
        # 未知品类必须抛出 ValueError，且错误信息包含指定文本
        with pytest.raises(ValueError, match="unknown category"):
            calc_tax(100, "other")


class TestFinalPrice:

    def test_member_minus_five(self):
        # 100 元打 20% 折，按折后价计 13% 税，再减会员优惠 5 元
        # 80 + 80 * 0.13 - 5 = 85.40
        assert final_price(100, 0.20, "general", True) == pytest.approx(85.40)

    def test_member_not_below_zero(self):
        # 会员优惠后即使为负数，最终价格也必须为 0
        # 1 + 1 * 0.13 - 5 < 0
        assert final_price(1, 0, "general", True) == pytest.approx(0.00)

    def test_tax_is_on_discounted_price(self):
        # 必须先打折，再按折后价计算税额
        # 折后价 80，税额 10.40，最终价格 90.40
        assert final_price(100, 0.20, "general", False) == pytest.approx(90.40)
