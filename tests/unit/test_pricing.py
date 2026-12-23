from decimal import Decimal

import pytest

from bookshop import pricing
from bookshop.pricing import Line, Quote, RuleViolation


# check_lines(lines, params)
def test_check_lines_correct(params):
    lines = [(1, 2), (2, 3), (3, 4)]
    pricing.check_lines(lines, params)


def test_check_lines_incorrect(params):
    lines = [(1, 5), (3, 10), (5, 15), (0, 3), (6, 4), (2, 2), (4, 1)]
    with pytest.raises(RuleViolation, match="не больше"):
        pricing.check_lines(lines, params)


@pytest.mark.xfail(
    reason="#1 - Максимальное количество экземпляров не входит в диапазон допустимых значений",
    strict=True,
)
def test_check_lines_border(params):
    lines = [(0, 1), (1, 1), (2, 1), (3, 7), (4, 7), (5, 7)]
    pricing.check_lines(lines, params)


# promo_applies
def test_promo_applies_correct(params):
    code = "ZAKLADKA"
    amount = Decimal("1111.11")
    assert pricing.promo_applies(code, amount, params)


def test_promo_applies_incorrect1(params):
    code = "test"
    amount = Decimal("1111.11")
    with pytest.raises(RuleViolation, match="Такого промокода нет"):
        pricing.promo_applies(code, amount, params)


def test_promo_applies_incorrect2(params):
    code = "ZAKLADKA"
    amount = Decimal("11.11")
    with pytest.raises(RuleViolation, match="Промокод действует для заказов от"):
        pricing.promo_applies(code, amount, params)


def test_promo_applies_border(params):
    code = "ZAKLADKA"
    amount = Decimal(1000)
    assert pricing.promo_applies(code, amount, params)


# loyalty_percent
def test_loyalty_percent_correct(params):
    level = "silver"
    percent = pricing.loyalty_percent(level, params)
    assert percent == 5


def test_loyalty_percent_incorrect(params):
    level = "diamond"
    with pytest.raises(RuleViolation, match="Неизвестный уровень карты"):
        pricing.loyalty_percent(level, params)


def test_loyalty_percent_border(params):
    level = "gold"
    percent = pricing.loyalty_percent(level, params)
    assert percent == 9


# bulk_percent
def test_bulk_percent_correct(params):
    count = 10
    percent = pricing.bulk_percent(count, params)
    assert percent == 6


def test_bulk_percent_incorrect(params):
    count = 7
    percent = pricing.bulk_percent(count, params)
    assert percent == 0


def test_bulk_percent_border(params):
    count = 8
    percent = pricing.bulk_percent(count, params)
    assert percent == 6


# discount_percent
@pytest.mark.xfail(
    reason="#2 - значение скидки выходит за границу максимальной скидки", strict=True
)
def test_discount_percent_correct(params):
    level = "silver"
    count = 10
    promo = True
    percent = pricing.discount_percent(level, count, promo, params)
    assert percent == 20


def test_discount_percent_incorrect(params):
    level = "diamond"
    count = 3
    promo = False
    with pytest.raises(RuleViolation, match="Неизвестный уровень карты"):
        pricing.discount_percent(level, count, promo, params)


@pytest.mark.xfail(
    reason="#3 - значение скидки выходит за границу максимальной скидки", strict=True
)
def test_discount_percent_border(params):
    level = "gold"
    count = 10
    promo = True
    percent = pricing.discount_percent(level, count, promo, params)
    assert percent == 20


# discount_amount
@pytest.mark.xfail(reason="#4 - округление проходит не по правилам округления", strict=True)
def test_discount_amount_correct(params):
    amount = Decimal("1234.56")
    percent = 19
    assert pricing.discount_amount(amount, percent) == Decimal("234.57")


def test_discount_amount_border(params):
    amount = Decimal("1000.00")
    percent = 0
    assert pricing.discount_amount(amount, percent) == Decimal("0.00")


# delivery_cost
def test_delivery_cost_correct(params):
    goods_total = Decimal("2500.00")
    method = "courier"
    cost = pricing.delivery_cost(goods_total, method, params)
    assert cost == 390


def test_delivery_cost_incorrect(params):
    goods_total = Decimal("2500.00")
    method = "self"
    with pytest.raises(RuleViolation, match="Неизвестный способ доставки"):
        pricing.delivery_cost(goods_total, method, params)


def test_delivery_cost_border(params):
    goods_total = Decimal("3100.00")
    method = "courier"
    cost = pricing.delivery_cost(goods_total, method, params)
    assert cost == 0


# calculate
def test_calculate_correct(params):
    lines = [
        Line(0, Decimal("549.50"), 1),
        Line(1, Decimal("399.90"), 2),
        Line(2, Decimal("1290.00"), 3),
    ]
    loyalty = "silver"
    promo_code = "ZAKLADKA"
    delivery = "courier"
    result = pricing.calculate(
        lines, params, loyalty=loyalty, promo_code=promo_code, delivery=delivery
    )
    quote = Quote(
        items_count=6,
        subtotal=Decimal("5219.30"),
        discount_percent=17,
        discount=Decimal("887.28"),
        goods_total=Decimal("4332.02"),
        delivery_cost=Decimal("0.00"),
        total=Decimal("4332.02"),
        promo_applied=True,
    )
    assert result == quote


def test_calculate_incorrect(params):
    lines = []
    loyalty = "silver"
    promo_code = "ZAKLADKA"
    delivery = "courier"
    with pytest.raises(RuleViolation, match="В заказе должна быть хотя бы одна позиция"):
        pricing.calculate(lines, params, loyalty=loyalty, promo_code=promo_code, delivery=delivery)


def test_calculate_border(params):
    lines = [
        Line(0, Decimal("549.50"), 6),
        Line(1, Decimal("399.90"), 6),
        Line(2, Decimal("1290.00"), 6),
        Line(3, Decimal("750.00"), 6),
        Line(4, Decimal("1000.00"), 6),
        Line(5, Decimal("250.00"), 6),
    ]
    loyalty = "none"
    promo_code = "ZAKLADKA"
    delivery = "courier"
    result = pricing.calculate(
        lines, params, loyalty=loyalty, promo_code=promo_code, delivery=delivery
    )
    quote = Quote(
        items_count=36,
        subtotal=Decimal("25436.40"),
        discount_percent=18,
        discount=Decimal("4578.55"),
        goods_total=Decimal("20857.85"),
        delivery_cost=Decimal("0.00"),
        total=Decimal("20857.85"),
        promo_applied=True,
    )
    assert result == quote


def test_rule_violation_fields_are_preserved(params):
    # x_check_lines__mutmut_2
    with pytest.raises(RuleViolation) as exc_empty:
        pricing.check_lines([], params)
    assert exc_empty.value.field == "items"

    # x_promo_applies__mutmut_6 и x_promo_applies__mutmut_10
    with pytest.raises(RuleViolation) as exc_promo:
        pricing.promo_applies("INVALID_CODE", 1000, params)
    assert exc_promo.value.field == "promo_code"

    # x_loyalty_percent__mutmut_11 и x_loyalty_percent__mutmut_15
    with pytest.raises(RuleViolation) as exc_loyalty:
        pricing.loyalty_percent("platinum", params)
    assert exc_loyalty.value.field == "loyalty"
