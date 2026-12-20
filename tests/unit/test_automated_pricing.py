from decimal import Decimal
import pytest
import json

from bookshop import pricing

#automated tests
@pytest.mark.parametrize(
    ("query"),
    [
        pytest.param("пушкин", marks=pytest.mark.tc("TC-001"), id="lowercase"),
        pytest.param("Пушкин", marks=pytest.mark.tc("TC-001"), id="normal"),
        pytest.param("ПУШКИН", marks=pytest.mark.tc("TC-001"), id="uppercase"),
    ]
)
def test_tc_001(client, query):
    books = client.get("/api/books", params={"q": query}).json()
    assert books == client.get("/api/books", params={"q": "Пушкин"}).json()

@pytest.mark.parametrize(
    ("id", "exp_code"),
    [
        pytest.param(1111, 404, marks=pytest.mark.tc("TC-002"), id="invalid_id"),
        pytest.param(1, 200, marks=pytest.mark.tc("TC-002"), id="valid_id"),
        pytest.param("string", 422,  marks=pytest.mark.tc("TC-002"), id="string_to_id")
    ]
)
def test_tc_002(client, id, exp_code):
    resp = client.get(f"/api/books/{id}")
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("line", "exp_code"),
    [
        pytest.param([], 422, marks=pytest.mark.tc("TC-003"), id="empty_list"),
        pytest.param([(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1)], 
                     200, 
                     marks=pytest.mark.tc("TC-003"),
                     id="6_items_list"),
        pytest.param([(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)],
                     422,
                     marks=pytest.mark.tc("TC-003"),
                     id="7_items_list")
    ]
)
def test_tc_003(client, line, exp_code):
    request_body = {
        "items": [{"book_id": item[0], "qty": item[1]} for item in line],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("line", "exp_code"),
    [
        pytest.param([(1, 1), (1, 1)], 
                     422, 
                     marks=pytest.mark.tc("TC-004"),
                     id="eq_amount"),
        pytest.param([(1, 1), (1, 2)], 
                     422, 
                     marks=pytest.mark.tc("TC-004"),
                     id="diff_amount"),
        pytest.param([(1, 1), (2, 1), (1, 1)], 
                     422, 
                     marks=pytest.mark.tc("TC-004"),
                     id="non_near"),
        pytest.param([(1, 1), (2, 2)], 
                     200, 
                     marks=pytest.mark.tc("TC-004"),
                     id="diff_books")
    ]
)
def test_tc_004(client, line, exp_code):
    request_body = {
        "items": [{"book_id": item[0], "qty": item[1]} for item in line],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("amount", "exp_code"),
    [
        pytest.param(0, 422, marks=pytest.mark.tc("TC-005"), id="zero_amount"),
        pytest.param(1, 200, marks=pytest.mark.tc("TC-005"), id="one_amount"),
        pytest.param(7, 
                     200, 
                     marks=[
                        pytest.mark.tc("TC-005"),
                        pytest.mark.xfail(reason="#1 (auto) - Максимальное количество экземпляров не входит в диапазон допустимых значений", strict=True)
                     ], 
                     id="max_qty_amount"),
        pytest.param(8, 422, marks=pytest.mark.tc("TC-005"), id="above_max_amount")
    ]
)
def test_tc_005(client, amount, exp_code):
    request_body = {
        "items": [{"book_id": 1, "qty": amount}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("amount", "exp_code"),
    [
        pytest.param(6, 409, marks=pytest.mark.tc("TC-006"), id="above_max"),
        pytest.param(5, 201, marks=pytest.mark.tc("TC-006"), id="max_amo"),
        pytest.param(0, 422, marks=pytest.mark.tc("TC-006"), id="zero_amo")
    ]
)
def test_tc_006(client, amount, exp_code):
    request_body = {
        "items": [{"book_id": 7, "qty": amount}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": "qwe",
            "email": "qwe@qwe.qwe"
        }
    }
    resp = client.post("/api/orders", json=request_body)
    assert resp.status_code == exp_code
    client.post("/api/admin/reset")

@pytest.mark.parametrize(
    ("name", "exp_code"),
    [
        pytest.param("q", 422, marks=pytest.mark.tc("TC-007"), id="one_symbol"),
        pytest.param("qq", 201, marks=pytest.mark.tc("TC-007"), id="two_symbols"),
        pytest.param("qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", 
                     201, 
                     marks=pytest.mark.tc("TC-007"),
                     id="50_symbols"),
        pytest.param("qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq",
                     422,
                     marks=pytest.mark.tc("TC-007"),
                     id="51_symbol")
    ]
)
def test_tc_007(client, name, exp_code):
    request_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": name,
            "email": "qwe@qwe.qwe"
        }
    }
    resp = client.post("/api/orders", json=request_body)
    assert resp.status_code == exp_code
    client.post("/api/admin/reset")

@pytest.mark.parametrize(
    ("email", "exp_code"),
    [
        pytest.param("test@test.com", 201, marks=pytest.mark.tc("TC-008"), id="correct_email"),
        pytest.param("testtest.com", 422, marks=pytest.mark.tc("TC-008"), id="no_@_sign"),
        pytest.param("test@test", 422, marks=pytest.mark.tc("TC-008"), id="no_domain_zone")
    ]
)
def test_tc_008(client, email, exp_code):
    request_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": "qq",
            "email": email
        }
    }
    resp = client.post("/api/orders", json=request_body)
    assert resp.status_code == exp_code
    client.post("/api/admin/reset")

@pytest.mark.parametrize(
    ("loyalty", "books", "promo", "expect"),
    [
        pytest.param("none", 
                     [(1, 1)],
                     "", 
                     0,
                     marks=pytest.mark.tc("TC-009"),
                     id="no_sales"),
        pytest.param("gold",
                     [(1, 4), (2, 4)],
                     "ZAKLADKA",
                     20,
                     marks=[pytest.mark.tc("TC-009"),
                            pytest.mark.xfail(reason="#2 (auto) - значение скидки выходит за границу максимальной скидки", strict=True)
                            ],
                     id="max_sale"),
        pytest.param("silver",
                     [(1, 4), (2, 4)],
                     "",
                     11,
                     marks=pytest.mark.tc("TC-009"),
                     id="not_max_sale")
    ]
)
def test_tc_009(client, loyalty, books, promo, expect):
    request_body = {
        "items": [{"book_id": item[0], "qty": item[1]} for item in books],
        "loyalty": loyalty,
        "promo_code": promo,
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["discount_percent"] == expect

@pytest.mark.parametrize(
    ("books", "exp_code"),
    [
        pytest.param([(1, 1)], 422, marks=pytest.mark.tc("TC-010"), id="below_promo_min"),
        pytest.param([(5, 1)], 200, marks=pytest.mark.tc("TC-010"), id="at_promo_min"),
        pytest.param([(7, 1)], 200, marks=pytest.mark.tc("TC-010"), id="above_promo_min"),
    ]
)
def test_tc_010(client, books, exp_code):
    request_body = {
        "items": [{"book_id": item[0], "qty": item[1]} for item in books],
        "loyalty": "none",
        "promo_code": "ZAKLADKA",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("delivery", "books", "exp_price"),
    [
        pytest.param("courier", [(1, 2), (7, 1)], Decimal("390.00"), marks=pytest.mark.tc("TC-011"), id="below_border_courier"),
        pytest.param("courier", [(5, 3)], Decimal("0.00"), marks=[pytest.mark.tc("TC-011"),
                                                                  pytest.mark.xfail(reason="#3 (auto) - Курьерская доставка платна на границе цены")], id="border_courier"),
        pytest.param("pickup", [(1, 2), (7, 1)], Decimal("0.00"), marks=pytest.mark.tc("TC-011"), id="below_pickup")
    ]
)
def test_tc_011(client, delivery, books, exp_price):
    request_body = {
        "items": [{"book_id": item[0], "qty": item[1]} for item in books],
        "loyalty": "none",
        "promo_code": "",
        "delivery": delivery
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["delivery_cost"] == exp_price

@pytest.mark.tc("TC-012")
def test_tc_012(client):
    get_book_before = client.get("/api/books/1")
    amount_before = get_book_before.json()["stock"]
    
    request_body = {
        "items": [{"book_id": 1, "qty": 3}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    
    get_book_after = client.get("/api/books/1")
    amount_after = get_book_after.json()["stock"]
    assert amount_before == amount_after

@pytest.mark.tc("TC-013")
def test_tc_013(client):
    order_body = {
        "items": [
            {
            "book_id": 1,
            "qty": 1
            }
        ],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": "qew",
            "email": "qwe@qwe.com"
        }
    }
    order = client.post("/api/orders", json=order_body)
    assert order.status_code == 201
    order_id = order.json()["id"]
    
    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 200
    
    order_ship = client.post(f"/api/orders/{order_id}/ship")
    assert order_ship.status_code == 200
    
    order_deliver = client.post(f"/api/orders/{order_id}/deliver")
    assert order_deliver.status_code == 200
    
    order_return = client.post(f"/api/orders/{order_id}/return")
    assert order_return.status_code == 200

@pytest.mark.tc("TC-014")
def test_tc_014(client):
    order_body = {
        "items": [
            {
            "book_id": 1,
            "qty": 1
            }
        ],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": "qew",
            "email": "qwe@qwe.com"
        }
    }
    order = client.post("/api/orders", json=order_body)
    assert order.status_code == 201
    order_id = order.json()["id"]
    
    order_ship = client.post(f"/api/orders/{order_id}/ship")
    assert order_ship.status_code == 409
    
    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 200
    
    order_cancel = client.post(f"/api/orders/{order_id}/cancel")
    assert order_cancel.status_code == 200
    
    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 409

@pytest.mark.tc("TC-015")
@pytest.mark.xfail(reason="#4 (auto) - невалидный json возвращает 422 вместо 400", strict=True)
def test_tc_015(client):
    resp = client.post(
        "/api/orders",
        content="invalid_json",
        headers={"Content-type": "application/json"}
    )
    print(resp.json())
    assert resp.status_code == 400

@pytest.mark.parametrize(
    ("promo", "exp_code"),
    [
        pytest.param(" ZAKLADKA ", 200, marks=pytest.mark.tc("TC-017"), id="with_spaces"),
        pytest.param(
            "zakladka",
            200,
            marks=[
                pytest.mark.tc("TC-017"),
                pytest.mark.xfail(reason="#5 (auto) - Регистр влияет на проверку промокода", strict=True)
            ],
            id="lowercase"
        ),
        pytest.param("INVALID", 422, marks=pytest.mark.tc("TC-017"), id="invalid_promo"),
        pytest.param("", 200, marks=pytest.mark.tc("TC-017"), id="empty_promo"),
    ]
)
def test_tc_017(client, promo, exp_code):
    request_body = {
        "items": [{"book_id": 7, "qty": 1}],
        "loyalty": "none",
        "promo_code": promo,
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == exp_code

@pytest.mark.parametrize(
    ("card", "exp_discount"),
    [
        pytest.param("none", 0, marks=pytest.mark.tc("TC-018"), id="no_card"),
        pytest.param("silver", 5, marks=pytest.mark.tc("TC-018"), id="silver_card"),
        pytest.param("gold", 9, marks=pytest.mark.tc("TC-018"), id="gold_card")
    ]
)
def test_tc_018(client, card, exp_discount):
    request_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": card,
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["discount_percent"] == exp_discount

@pytest.mark.tc("TC-019")
def test_tc_019(client):
    no_disc_body = {
        "items": [{"book_id": 1, "qty": 4}, 
                  {"book_id": 2, "qty": 3}],
        "loyaly": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=no_disc_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["discount_percent"] == 0
    
    disc_body = {
        "items": [{"book_id": 1, "qty": 4}, 
                  {"book_id": 2, "qty": 4}],
        "loyaly": "none",
        "promo_code": "",
        "delivery": "pickup"
    }
    resp = client.post("/api/quote", json=disc_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["discount_percent"] == 6

@pytest.mark.tc("TC-020")
@pytest.mark.xfail(reason="#6 (auto) - Округление происходит всегда путем отбрасывания")
def test_tc_020(client):
    request_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "gold",
        "promo_code": "",
        "delivery_code": "pickup"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["discount"] == 49.46

@pytest.mark.tc("TC-021")
@pytest.mark.xfail(reason="#7 (auto) - Необходимость начислять плату за курьерскую доставку происходит исходя из исходной цены")
def test_tc_021(client):
    request_body = {
        "items": [{"book_id": 3, "qty": 2}],
        "loyalty": "silver",
        "promo_code": "ZAKLADKA",
        "delivery_code": "courier"
    }
    resp = client.post("/api/quote", json=request_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == 2531.40

@pytest.mark.tc("TC-022")
@pytest.mark.xfail(reason="#7 (auto) - Заказ можно отменить со статуса \"Доставляется\"", strict=True)
def test_tc_022(client):
    order_body = {
        "items": [
            {
            "book_id": 1,
            "qty": 1
            }
        ],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": {
            "name": "qew",
            "email": "qwe@qwe.com"
        }
    }
    order = client.post("/api/orders", json=order_body)
    assert order.status_code == 201
    order_id = order.json()["id"]
    
    assert client.post(f"/api/orders/{order_id}/pay").status_code == 200
    assert client.post(f"/api/orders/{order_id}/pay").status_code == 409
    
    assert client.post(f"/api/orders/{order_id}/ship").status_code == 200
    assert client.post(f"/api/orders/{order_id}/cancel").status_code == 409
    
    assert client.post(f"/api/orders/{order_id}/deliver").status_code == 200
    assert client.post(f"/api/orders/{order_id}/cancel").status_code == 409

@pytest.mark.tc("TC-023")
def test_tc_023(client):
    order_body = {
        "items": [
            {
            "book_id": 6,
            "qty": 1
            }
        ],
        "loyalty": "gold",
        "promo_code": "",
        "delivery": "courier"
    }
    order = client.post("/api/quote", json=order_body)
    assert order.status_code == 200
    data = order.json()
    assert data["discount"] == Decimal("22.50")
    assert data["delivery_cost"] == Decimal("390.00")
    assert data["total"] == Decimal("617.50")