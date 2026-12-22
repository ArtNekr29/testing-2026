from playwright.sync_api import Page, expect


class CatalogPage:
    def __init__(self, page: Page):
        self.page = page

        self.search_input = page.get_by_label("Поиск по названию или автору")
        self.rows = page.get_by_test_id("book-row")
        # CSS используется потому, что у <p id="empty"> нет role, label и data-testid
        self.empty_message = page.locator("#empty")

        self.name_input = page.get_by_label("Имя")
        self.email_input = page.get_by_label("Электронная почта")
        self.loyalty_select = page.get_by_label("Карта лояльности")
        # CSS используется потому, что надпись "Промокод" обернута в <span>, а не в <label>, и нет data-testid
        self.promo_input = page.locator("#promo")

        self.calculate_button = page.get_by_role("button", name="Рассчитать")
        self.order_button = page.get_by_role("button", name="Оформить заказ")
        self.error_alert = page.get_by_role("alert")

        self.summary = page.get_by_test_id("summary")
        self.items_count = page.get_by_test_id("items-count")
        self.subtotal = page.get_by_test_id("subtotal")
        self.discount_percent = page.get_by_test_id("discount-percent")
        self.discount = page.get_by_test_id("discount")
        self.delivery_cost = page.get_by_test_id("delivery-cost")
        self.total = page.get_by_test_id("total")

    def open(self) -> "CatalogPage":
        self.page.goto("/")
        expect(self.rows.first).to_be_visible()
        return self

    def add(self, title: str, qty: int) -> None:
        self.page.get_by_label(f"Количество: {title}").fill(str(qty))
    
    def search(self, query: str) -> None:
        self.search_input.fill(query)
    
    def select_delivery(self, label: str) -> None:
        self.page.get_by_role("radio", name=label).check()
    
    def fill_customer(self, name: str, email: str, loyalty: str = "Нет карты", promo: str = "") -> None:
        self.name_input.fill(name)
        self.email_input.fill(email)
        self.loyalty_select.select_option(label=loyalty)
        if promo:
            self.promo_input.fill(promo)
    
    def calculate(self) -> None:
        self.calculate_button.click()
    
    def submit_order(self) -> None:
        self.order_button.click()