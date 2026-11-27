
import pytest

from app.price import apply_discount, calc_tax, final_price


def test_discount_basic():
    assert apply_discount(100, 0.10) == pytest.approx(90.00)


def test_general_case_insensitive():
    # AI 候选：认为品类名称不区分大小写
    assert calc_tax(100, "General") == pytest.approx(13.00)


def test_coupon_stacking():
    # AI 候选：认为可以叠加 5 元优惠券
    assert final_price(100, 0.10, "general", coupon=5) == pytest.approx(96.70)


def test_discount_float_comparison():
    # AI 候选：直接使用浮点运算结果进行精确比较
    assert apply_discount(0.1, 0.1) == 0.1 * (1 - 0.1)


def test_agri_tax():
    assert calc_tax(100, "agri") == pytest.approx(9.00)


def test_member_price():
    assert final_price(100, 0.20, "general", True) == pytest.approx(85.40)
