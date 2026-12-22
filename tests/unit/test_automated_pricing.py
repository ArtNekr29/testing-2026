from decimal import Decimal
import pytest

from bookshop import pricing, catalog, orders
from bookshop.catalog import OutOfStock
from bookshop.orders import BookNotFound, Customer, InvalidTransition, ItemRequest, Shop, Status
from bookshop.variants import Params


#automated tests
@pytest.mark.parametrize(
    ("query"),
    [
        pytest.param("пушкин", marks=pytest.mark.tc("TC-001"), id="lowercase"),
        pytest.param("Пушкин", marks=pytest.mark.tc("TC-001"), id="normal"),
        pytest.param("ПУШКИН", marks=pytest.mark.tc("TC-001"), id="uppercase"),
    ]
)
def test_tc_001(shop, query):
    books = shop.catalog.search(query)
    assert books[0] == catalog.Book(id=8, title='Евгений Онегин', author='Александр Пушкин', price=Decimal('500.00'), stock=25)

@pytest.mark.parametrize(
    ("id", "exp_result"),
    [
        pytest.param(
            1111, 
            None, 
            marks=pytest.mark.tc("TC-002"), 
            id="invalid_id"
        ),
        pytest.param(
            1, 
            catalog.Book(1, "Мастер и Маргарита", "Михаил Булгаков", Decimal("549.50"), 20), 
            marks=pytest.mark.tc("TC-002"), 
            id="valid_id"
        ),
        pytest.param(
            "string", 
            None,  
            marks=pytest.mark.tc("TC-002"), 
            id="string_to_id"
        )
    ]
)
def test_tc_002(shop, id, exp_result):
    book = shop.catalog.find(id)
    assert book == exp_result

@pytest.mark.parametrize(
    ("line", "is_valid"),
    [
        pytest.param([], False, marks=pytest.mark.tc("TC-003"), id="empty_list"),
        pytest.param(
            [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1)], 
            True, 
            marks=pytest.mark.tc("TC-003"),
            id="6_items_list"
        ),
        pytest.param(
            [(1, 1), (2, 1), (3, 1), (4, 1), (5, 1), (6, 1), (7, 1)],
            False,
            marks=pytest.mark.tc("TC-003"),
            id="7_items_list"
        )
    ]
)
def test_tc_003(shop, line, is_valid):
    items = [ItemRequest(v[0], v[1]) for v in line]
    if is_valid:
        shop.quote(items)
    else:
        with pytest.raises(pricing.RuleViolation):
            shop.quote(items)

@pytest.mark.parametrize(
    ("line", "is_correct"),
    [
        pytest.param([(1, 1), (1, 1)], 
                     False, 
                     marks=pytest.mark.tc("TC-004"),
                     id="eq_amount"),
        pytest.param([(1, 1), (1, 2)], 
                     False, 
                     marks=pytest.mark.tc("TC-004"),
                     id="diff_amount"),
        pytest.param([(1, 1), (2, 1), (1, 1)], 
                     False, 
                     marks=pytest.mark.tc("TC-004"),
                     id="non_near"),
        pytest.param([(1, 1), (2, 2)], 
                     True, 
                     marks=pytest.mark.tc("TC-004"),
                     id="diff_books")
    ]
)
def test_tc_004(shop, line, is_correct):
    items = [ItemRequest(v[0], v[1]) for v in line]
    if is_correct:
        shop.quote(items)
    else:
        with pytest.raises(pricing.RuleViolation):
            shop.quote(items)

@pytest.mark.parametrize(
    ("amount", "is_correct"),
    [
        pytest.param(0, False, marks=pytest.mark.tc("TC-005"), id="zero_amount"),
        pytest.param(1, True, marks=pytest.mark.tc("TC-005"), id="one_amount"),
        pytest.param(7, 
                     True, 
                     marks=[
                        pytest.mark.tc("TC-005"),
                        pytest.mark.xfail(reason="#1 (auto) - Максимальное количество экземпляров не входит в диапазон допустимых значений", strict=True)
                     ], 
                     id="max_qty_amount"),
        pytest.param(8, False, marks=pytest.mark.tc("TC-005"), id="above_max_amount")
    ]
)
def test_tc_005(shop, amount, is_correct):
    items = [ItemRequest(1, amount)]
    if is_correct:
        shop.quote(items)
    else:
        with pytest.raises(pricing.RuleViolation):
            shop.quote(items)

@pytest.mark.parametrize(
    ("amount", "exc"),
    [
        pytest.param(6, OutOfStock, marks=pytest.mark.tc("TC-006"), id="above_max"),
        pytest.param(5, None, marks=pytest.mark.tc("TC-006"), id="max_amo"),
        pytest.param(0, pricing.RuleViolation, marks=pytest.mark.tc("TC-006"), id="zero_amo")
    ]
)
def test_tc_006(shop, amount, exc):
    items = [ItemRequest(7, amount)]
    customer = orders.Customer("qwe", "qwe@qwe.com")
    if exc:
        with pytest.raises(exc):
            shop.create(customer, items)
    else: 
        order = shop.create(customer, items)
        assert order.status == Status.NEW
    shop.reset()

@pytest.mark.parametrize(
    ("name", "exc"),
    [
        pytest.param("q", pricing.RuleViolation, marks=[
                pytest.mark.tc("TC-007"),
                pytest.mark.xfail(reason="Некорректное значение имени не вызывает ошибку RuleViolation", strict=True)
            ], id="one_symbol"),
        pytest.param("qq", None, marks=pytest.mark.tc("TC-007"), id="two_symbols"),
        pytest.param("qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq", 
                     None, 
                     marks=pytest.mark.tc("TC-007"),
                     id="50_symbols"),
        pytest.param(
            "qqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqqq",
            pricing.RuleViolation,
            marks=[
                pytest.mark.tc("TC-007"),
                pytest.mark.xfail(reason="Некорректное значение имени не вызывает ошибку RuleViolation", strict=True)
            ],
            id="51_symbol")
    ]
)
def test_tc_007(shop, name, exc):
    items = [ItemRequest(1, 1)]
    customer = orders.Customer(name, "qwe@qwe.com")
    if exc:
        with pytest.raises(exc):
            shop.create(customer, items)
    else: 
        order = shop.create(customer, items)
        assert order.status == Status.NEW
    shop.reset()

@pytest.mark.parametrize(
    ("email", "exc"),
    [
        pytest.param("test@test.com", None, marks=pytest.mark.tc("TC-008"), id="correct_email"),
        pytest.param("testtest.com", pricing.RuleViolation, marks=[pytest.mark.tc("TC-008"),
                                                                   pytest.mark.xfail(reason="Некорректное значение почты не вызывает ошибку RuleViolation", strict=True)
                                                                   ], id="no_@_sign"),
        pytest.param("test@test", pricing.RuleViolation, marks=[pytest.mark.tc("TC-008"),
                                                                pytest.mark.xfail(reason="Некорректное значение почты не вызывает ошибку RuleViolation", strict=True)], id="no_domain_zone")
    ]
)
def test_tc_008(shop, email, exc):
    items = [ItemRequest(1, 1)]
    customer = orders.Customer("qwe", email)
    if exc:
        with pytest.raises(exc):
            shop.create(customer, items)
    else: 
        order = shop.create(customer, items)
        assert order.status == Status.NEW
    shop.reset()

@pytest.mark.parametrize(
    ("loyalty", "books_amount", "promo", "expect"),
    [
        pytest.param("none", 1, "", 0,marks=pytest.mark.tc("TC-009"),id="no_sales"),
        pytest.param("gold", 8, "ZAKLADKA", 20,
                     marks=[pytest.mark.tc("TC-009"),
                            pytest.mark.xfail(reason="#2 (auto) - значение скидки выходит за границу максимальной скидки", strict=True)
                            ],
                     id="max_sale"),
        pytest.param("silver", 8, "", 11, marks=pytest.mark.tc("TC-009"), id="not_max_sale")
    ]
)
def test_tc_009(params, loyalty, books_amount, promo, expect):
    real = pricing.discount_percent(loyalty, books_amount, promo, params)
    assert real == expect

@pytest.mark.parametrize(
    ("price", "exp"),
    [
        pytest.param(Decimal("999.99"), False, marks=pytest.mark.tc("TC-010"), id="below_promo_min"),
        pytest.param(Decimal("1000.00"), True, marks=pytest.mark.tc("TC-010"), id="at_promo_min"),
        pytest.param(Decimal("1000.01"), True, marks=pytest.mark.tc("TC-010"), id="above_promo_min"),
    ]
)
def test_tc_010(params, price, exp):
    if exp:
        is_applied = pricing.promo_applies("ZAKLADKA", price, params)
        assert is_applied == exp
    else:
        with pytest.raises(pricing.RuleViolation):
            pricing.promo_applies("ZAKLADKA", price, params)

@pytest.mark.parametrize(
    ("delivery", "price", "exp_price"),
    [
        pytest.param("courier", Decimal("2999.99"), Decimal("390.00"), marks=pytest.mark.tc("TC-011"), id="below_border_courier"),
        pytest.param("courier", Decimal("3000.00"), Decimal("0.00"), marks=[pytest.mark.tc("TC-011"),
                                                                    pytest.mark.xfail(reason="#3 (auto) - Курьерская доставка платна на границе цены")], id="border_courier"),
        pytest.param("pickup", Decimal("3000.01"), Decimal("0.00"), marks=pytest.mark.tc("TC-011"), id="below_pickup")
    ]
)
def test_tc_011(params, delivery, price, exp_price):
    real = pricing.delivery_cost(price, delivery, params)
    assert real == exp_price

@pytest.mark.tc("TC-012")
def test_tc_012(shop):
    amount_before = shop.catalog.find(1).stock
    shop.quote([ItemRequest(1, 3)])
    assert shop.catalog.find(1).stock == amount_before

@pytest.mark.tc("TC-013")
def test_tc_013(shop):
    order = shop.create(Customer("qwe", "qwe@qwe.com"), [ItemRequest(1, 1)])
    assert order.status == Status.NEW
    order_id = order.id
    
    shop.pay(order_id)
    assert order.status == Status.PAID
    
    shop.ship(order_id)
    assert order.status == Status.SHIPPED
    
    shop.deliver(order_id)
    assert order.status == Status.DELIVERED
    
    shop.return_order(order_id)
    assert order.status == Status.RETURNED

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

