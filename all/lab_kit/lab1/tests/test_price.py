"""实验 1：请把下面的半成品补到 >= 8 条有效断言（每条断言都必须可能失败）

判定有效的三条标准：
1) 断言基于 SPEC.md，不是基于代码实现；
2) 断言能因为某处缺陷而失败（写 assert True / 只判类型都不算）；
3) 断言包含预期值，不是只判"不抛异常"。
"""
import pytest

from app.price import apply_discount, calc_tax, final_price


class TestApplyDiscount:
    def test_regular(self):
        # TODO: 100 元打 10% 折 => 90.00
        pass

    def test_boundary_rate_zero(self):
        # TODO: 折扣为 0 时等于原价
        pass

    def test_boundary_rate_max(self):
        # TODO: 折扣 0.30 是合法上限
        pass

    def test_invalid_rate_over_max(self):
        # TODO: 0.31 必须抛 ValueError
        pass

    def test_invalid_amount_negative(self):
        # TODO: 负数金额必须抛 ValueError
        pass

    def test_rounding_half_up(self):
        # TODO: 找一个四舍五入能暴露截断的输入，例如 0.005 级别
        pass


class TestCalcTax:
    def test_general(self):
        pass

    def test_agri(self):
        pass

    def test_service(self):
        pass

    def test_unknown_category(self):
        pass


class TestFinalPrice:
    def test_member_minus_five(self):
        pass

    def test_member_not_below_zero(self):
        # TODO: 会员减 5 元后不得为负
        pass

    def test_tax_is_on_discounted_price(self):
        # TODO: 税应按折后价计，而不是原价
        pass
