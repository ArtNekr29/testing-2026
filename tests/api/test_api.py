from decimal import Decimal

import pytest

CUSTOMER = {"name": "test", "email": "test@test.com"}


def test_get_health(client):
    resp = client.get("/api/health")
    assert resp.status_code == 200


def test_get_variant(client):
    resp = client.get("/api/variant")
    assert resp.status_code == 200
    assert resp.json()["variant"] == 6


def test_get_book_list(client):
    resp = client.get("/api/books")
    assert resp.status_code == 200
    assert resp.json() != []


def test_get_books_list_filtered(client):
    resp = client.get("/api/books", params={"q": "Мастер"})
    assert resp.status_code == 200
    assert resp.json() != []


def test_get_book_by_id(client):
    resp = client.get("/api/books/1")
    assert resp.status_code == 200
    exp_body = {
        "id": 1,
        "title": "Мастер и Маргарита",
        "author": "Михаил Булгаков",
        "price": 549.5,
        "stock": 20,
    }
    assert resp.json() == exp_body


def test_post_quote(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
    }
    resp = client.post("/api/quote", json=resp_body)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total"] == Decimal("549.50")


def test_post_new_order(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    resp = client.post("/api/orders", json=resp_body)
    assert resp.status_code == 201
    client.post("/api/admin/reset")


def test_get_orders(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    resp = client.post("/api/orders", json=resp_body)
    assert resp.status_code == 201
    oid = resp.json()["id"]

    orders = client.get("/api/orders")
    assert orders.status_code == 200

    order = client.get(f"/api/orders/{oid}")
    assert order.status_code == 200

    client.post("/api/admin/reset")


def test_post_order_life_cycle(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 201
    order_id = order.json()["id"]

    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 200

    order_ship = client.post(f"/api/orders/{order_id}/ship")
    assert order_ship.status_code == 200

    order_deliver = client.post(f"/api/orders/{order_id}/deliver")
    assert order_deliver.status_code == 200

    client.post("/api/admin/reset")


def test_post_order_cancel(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 201
    order_id = order.json()["id"]

    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 200

    order_cancel = client.post(f"/api/orders/{order_id}/cancel")
    assert order_cancel.status_code == 200


def test_post_order_return(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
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


@pytest.mark.negative
def test_get_unreal_book(client):
    book = client.get(f"/api/books/{9999}")
    assert book.status_code == 404


@pytest.mark.negative
def test_post_empty_quote(client):
    resp_body = {
        "items": [],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
    }
    quote = client.post("/api/quote", json=resp_body)
    assert quote.status_code == 422


@pytest.mark.negative
def test_post_empty_order(client):
    resp_body = {
        "items": [],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 422


@pytest.mark.negative
def test_post_ship_unpayed(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 201
    order_id = order.json()["id"]

    order_ship = client.post(f"/api/orders/{order_id}/ship")
    assert order_ship.status_code == 409

    client.post("/api/admin/reset")


@pytest.mark.negative
@pytest.mark.xfail(reason="Отправленный заказ может быть отменен", strict=True)
def test_post_cancel_shipped(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 201
    order_id = order.json()["id"]

    order_pay = client.post(f"/api/orders/{order_id}/pay")
    assert order_pay.status_code == 200

    order_ship = client.post(f"/api/orders/{order_id}/ship")
    assert order_ship.status_code == 200

    order_cancel = client.post(f"/api/orders/{order_id}/cancel")
    assert order_cancel.status_code == 409

    client.post("/api/admin/reset")


@pytest.mark.negative
def test_post_return_undelivered(client):
    resp_body = {
        "items": [{"book_id": 1, "qty": 1}],
        "loyalty": "none",
        "promo_code": "",
        "delivery": "pickup",
        "customer": CUSTOMER,
    }
    order = client.post("/api/orders", json=resp_body)
    assert order.status_code == 201
    order_id = order.json()["id"]

    order_deliver = client.post(f"/api/orders/{order_id}/return")
    assert order_deliver.status_code == 409

    client.post("/api/admin/reset")
