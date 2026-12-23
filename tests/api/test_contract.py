import pytest
import schemathesis
from hypothesis import settings
from schemathesis.specs.openapi.checks import (
    allow_header_conformance,
    positive_data_acceptance,
)

from bookshop.api import create_app
from bookshop.variants import load_params

schema = (
    schemathesis.openapi.from_asgi("/openapi.json", create_app(load_params()))
    .exclude(path="/api/orders", method="POST")
    .exclude(path="/api/quote", method="post")
)


@schema.parametrize()
@settings(max_examples=25, derandomize=True)
def test_api_matches_schema(case):
    case.call_and_validate(excluded_checks=[positive_data_acceptance, allow_header_conformance])


@pytest.mark.xfail(reason="ST101 - падение при огромных числах", strict=True)
def test_api_large_val(client):
    payload = {
        "items": [{"book_id": 9223372036854775808, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {"name": "qwe", "email": "qwe@qwe.com"},
    }
    resp = client.post("/api/orders", json=payload)
    assert resp.status_code == 422
