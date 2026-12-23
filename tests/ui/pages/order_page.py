from playwright.sync_api import Page, expect


class OrderPage:
    def __init__(self, page: Page):
        self.page = page

        # Шапка и общая информация
        self.order_id = page.get_by_test_id("order-id")
        self.back_link = page.get_by_role("link", name="Вернуться в каталог")
        self.error_alert = page.get_by_role("alert")

        # Статус и клиент
        self.status = page.get_by_test_id("order-status")
        self.customer = page.get_by_test_id("customer")

        # Кнопки переходов статусов
        self.pay_button = page.get_by_role("button", name="Оплатить")
        self.ship_button = page.get_by_role("button", name="Передать в доставку")
        self.deliver_button = page.get_by_role("button", name="Отметить доставку")
        self.return_button = page.get_by_role("button", name="Оформить возврат")
        self.cancel_button = page.get_by_role("button", name="Отменить заказ")

        # Состав и итоги
        self.lines_table = page.get_by_test_id("order-lines")
        self.subtotal = page.get_by_test_id("subtotal")
        self.discount = page.get_by_test_id("discount")
        self.delivery_cost = page.get_by_test_id("delivery-cost")
        self.total = page.get_by_test_id("total")

        # История переходов
        self.history = page.get_by_test_id("history")
        self.history_items = self.history.get_by_role("listitem")

    def open(self, order_id: int | str) -> "OrderPage":
        self.page.goto(f"/orders/{order_id}")
        expect(self.status).to_be_visible()
        return self

    def pay(self) -> None:
        self.pay_button.click()

    def ship(self) -> None:
        self.ship_button.click()

    def deliver(self) -> None:
        self.deliver_button.click()

    def return_order(self) -> None:
        self.return_button.click()

    def cancel(self) -> None:
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.cancel_button.click()

    def back_to_catalog(self) -> None:
        self.back_link.click()
