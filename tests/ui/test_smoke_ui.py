"""Дымовой UI-тест: главная страница открывается. Остальные UI-тесты — через Page Object (ЛР3)."""
import pytest

from playwright.sync_api import Page, expect

from tests.ui.pages.catalog_page import CatalogPage
from tests.ui.pages.order_page import OrderPage

def test_home_page_opens(page: Page):
    page.goto("/")
    expect(page).to_have_title("Книжная лавка")


def test_search(page: Page):
    cat = CatalogPage(page).open()
    
    cat.search("Пушкин")
    expect(cat.rows).to_have_count(1)
    expect(cat.rows.first).to_contain_text("Евгений Онегин")
    expect(cat.empty_message).to_be_hidden()
    
    cat.search("Error String")
    expect(cat.rows).to_have_count(0)
    expect(cat.empty_message).to_be_visible()

def test_calculate(page: Page):
    cat = CatalogPage(page).open()
    
    cat.add("Чистый код", 2)
    cat.select_delivery("Самовывоз")
    cat.fill_customer("", "", "Нет карты", "ZAKLADKA")
    cat.calculate()
    
    expect(cat.summary).to_be_visible()
    expect(cat.subtotal).to_have_text("2580,00 ₽")
    expect(cat.delivery_cost).to_have_text("бесплатно")
    expect(cat.total).to_have_text("2270,40 ₽")

def test_empty_cart(page: Page):
    cat = CatalogPage(page).open()
    
    cat.fill_customer("test", "test@test.com", "Серебряная", "ZAKLADKA")
    # cat.add("Чистый код", 2)
    cat.select_delivery("Самовывоз")
    cat.submit_order()
    
    expect(cat.error_alert).to_be_visible()
    expect(cat.error_alert).to_have_text("Выберите хотя бы одну книгу")

def test_create_order(page: Page):
    cat = CatalogPage(page).open()
    
    cat.add("Чистый код", 2)
    cat.select_delivery("Самовывоз")
    cat.fill_customer("test", "test@test.com", "Серебряная", "ZAKLADKA")
    
    cat.submit_order()
    
    order = OrderPage(page)
    expect(order.order_id).to_have_text("1")
    expect(order.status).to_have_text("Новый")
    expect(order.customer).to_have_text("test, test@test.com")
    expect(order.total).to_have_text("2141,40 ₽")

def test_lifecycle(page: Page):
    catalog = CatalogPage(page).open()
    catalog.add("Евгений Онегин", 1)
    catalog.fill_customer(name="test", email="test@test.com")
    catalog.submit_order()

    order = OrderPage(page)
    expect(order.status).to_have_text("Новый")
    
    order.pay()
    expect(order.status).to_have_text("Оплачен")
    expect(order.ship_button).to_be_visible()
    expect(order.pay_button).to_be_hidden()

    order.ship()
    expect(order.status).to_have_text("Передан в доставку")
    expect(order.deliver_button).to_be_visible()
    expect(order.cancel_button).to_be_hidden()

    order.deliver()
    expect(order.status).to_have_text("Доставлен")
    expect(order.return_button).to_be_visible()

    order.return_order()
    expect(order.status).to_have_text("Возвращён")
    expect(order.return_button).to_be_hidden()
    expect(order.history_items).to_have_text(
        ["Новый", "Оплачен", "Передан в доставку", "Доставлен", "Возвращён"]
    )

@pytest.mark.xfail(reason="После отмены статус остаётся 'Новый'; https://github.com/ArtNekr29/testing-2026/issues/7")
def test_cancel_order(page: Page):
    catalog = CatalogPage(page).open()
    catalog.add("Евгений Онегин", 1)
    catalog.fill_customer(name="test", email="test@test.com")
    catalog.submit_order()

    order = OrderPage(page)
    expect(order.status).to_have_text("Новый")

    order.cancel()

    expect(order.cancel_button).to_be_hidden()
    expect(order.pay_button).to_be_hidden()
    expect(order.history_items).to_have_text(["Новый", "Отменён"])
    expect(order.status).to_have_text("Отменён")