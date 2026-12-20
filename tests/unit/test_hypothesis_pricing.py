from hypothesis import given, settings
from hypothesis import strategies as st
import pytest

import bookshop
from bookshop import pricing, variants
from bookshop.pricing import Line

loyalties = st.sampled_from(["none", "silver", "gold"])
qtys = st.integers(min_value=1, max_value=50)
promos = st.booleans()

@pytest.mark.xfail(reason="#1 (hypothesis) - Скидка выходит за максимально допустимое значение")
@settings(max_examples=200, derandomize=True)
@given(loyalty=loyalties, qty=qtys, promo=promos)
def test_discount(params, loyalty, qty, promo):
    res = pricing.discount_percent(loyalty, qty, promo, params)
    loyalty_map = {
        "none": 0,
        "silver": params.silver_pct,
        "gold": params.gold_pct,
    }
    expected = loyalty_map[loyalty]
    if qty >= params.bulk_qty:
        expected += params.bulk_pct
    if promo:
        expected += params.promo_pct

    expected = min(expected, params.max_discount_pct)

    assert res == expected
    assert res <= params.max_discount_pct
