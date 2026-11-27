
import pytest

from app.price import apply_discount, calc_tax, final_price


# ==================== 1. apply_discount ====================

class TestAIGeneratedDiscount:

    # SPEC §1：正常折扣计算
    def test_normal_discount(self):
        assert apply_discount(100, 0.10) == pytest.approx(90.00)

    # SPEC §1：折扣力度下限为 0，且包含端点
    def test_zero_discount(self):
        assert apply_discount(100, 0) == pytest.approx(100.00)

    # SPEC §1：折扣力度上限为 0.30，且包含端点
    def test_max_discount(self):
        assert apply_discount(100, 0.30) == pytest.approx(70.00)

    # SPEC §1：折扣力度超过 0.30 必须抛出 ValueError
    def test_discount_over_max(self):
        with pytest.raises(ValueError):
            apply_discount(100, 0.31)

    # SPEC §1：折扣力度小于 0 必须抛出 ValueError
    def test_negative_discount(self):
        with pytest.raises(ValueError):
            apply_discount(100, -0.01)

    # SPEC §1：原价为 0 时，折后价为 0
    def test_zero_amount(self):
        assert apply_discount(0, 0.20) == pytest.approx(0.00)

    # SPEC §1：负数原价必须抛出 ValueError
    def test_negative_amount(self):
        with pytest.raises(ValueError):
            apply_discount(-1, 0.10)

    # SPEC §1：必须采用 ROUND_HALF_UP 保留两位小数
    def test_round_half_up(self):
        assert apply_discount(0.125, 0) == pytest.approx(0.13)


# ==================== 2. calc_tax ====================

class TestAIGeneratedTax:

    # SPEC §2：general 税率为 13%
    def test_general_tax(self):
        assert calc_tax(100, "general") == pytest.approx(13.00)

    # SPEC §2：agri 税率为 9%
    def test_agri_tax(self):
        assert calc_tax(100, "agri") == pytest.approx(9.00)

    # SPEC §2：service 税率为 6%
    def test_service_tax(self):
        assert calc_tax(100, "service") == pytest.approx(6.00)

    # SPEC §2：零金额对应零税额
    def test_zero_tax(self):
        assert calc_tax(0, "general") == pytest.approx(0.00)

    # SPEC §2：负数金额必须抛出 ValueError
    def test_negative_tax_amount(self):
        with pytest.raises(ValueError):
            calc_tax(-1, "general")

    # SPEC §2：未知品类必须抛出 ValueError
    # 错误信息必须包含 unknown category
    def test_unknown_category(self):
        with pytest.raises(ValueError, match="unknown category"):
            calc_tax(100, "other")

    # SPEC §4：品类名称区分大小写，General 属于未知品类
    def test_category_case_sensitive(self):
        with pytest.raises(ValueError, match="unknown category"):
            calc_tax(100, "General")


# ==================== 3. final_price ====================

class TestAIGeneratedFinalPrice:

    # SPEC §3：会员在含税总额基础上减 5 元
    def test_member_discount(self):
        assert final_price(100, 0.20, "general", True) == pytest.approx(85.40)

    # SPEC §3：会员优惠后金额不得小于 0
    def test_member_price_not_negative(self):
        assert final_price(1, 0, "general", True) == pytest.approx(0.00)

    # SPEC §3：先打折，再对折后价计税
    def test_tax_after_discount(self):
        assert final_price(100, 0.20, "general", False) == pytest.approx(90.40)

    # SPEC §3：默认非会员不减 5 元
    def test_default_non_member(self):
        assert final_price(100, 0.20, "general") == pytest.approx(90.40)
