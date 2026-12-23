# Мутационное тестирование (ЛР4)

## Запуск

<!-- Где и как запускали mutmut (CI на ubuntu или WSL), какая конфигурация [tool.mutmut],
     сколько заняло времени. Ссылка на прогон в Actions. -->
Запуск производился на CI на ubuntu. Конфигурация:


```toml
[tool.mutmut]
source_paths = ["src/bookshop"]
only_mutate = ["src/bookshop/pricing.py", "src/bookshop/orders.py"]
pytest_add_cli_args_test_selection = ["tests/unit"]
also_copy = ["variant.toml"]
```

Прогон тестов занял 26 секунд, скорость тестирования: 18.64 мутации/секунду

## Итог

<!-- Заполните числами из `mutmut results` или mutants/mutmut-cicd-stats.json. -->

| Показатель | Значение |
|------------|----------|
| Всего мутантов | 376 |
| Убито (killed) | 285 |
| Выжило (survived) | 73 |
| Таймаут (timeout) | 0 |
| Mutation score, % | 75.80 |


## Разбор выживших мутантов

<!-- Не меньше трёх выживших мутантов: что изменил mutmut (`mutmut show <имя>`), почему тесты
     этого не заметили, какой тест вы добавили или почему мутант эквивалентный. -->

### 1. `bookshop.pricing.x_check_lines__mutmut_2`
* **Что изменил `mutmut` (`mutmut show`):**
  ```diff
  def check_lines(lines: Sequence[tuple[int, int]], params: Params) -> None:
      """Проверяет позиции заказа: (book_id, qty). R-02, R-03."""
      if not lines:
  -       raise RuleViolation("items", "В заказе должна быть хотя бы одна позиция")
  +       raise RuleViolation(None, "В заказе должна быть хотя бы одна позиция")
  ```
* **Почему тесты этого не заметили:** существовавший негативный тест проверял только сам факт выброса исключения `RuleViolation` при передаче пустого списка позиций, но не проверял атрибут `exc_info.value.field`, содержащий имя поля с ошибкой валидации.
* **Принятое решение:** в тест валидации пустого заказа добавлена проверка `assert exc_info.value.field == "items"`. После повторного запуска в CI мутант перешёл в статус `killed`.

---

### 2. `bookshop.pricing.x_promo_applies__mutmut_6` и `bookshop.pricing.x_promo_applies__mutmut_10`
* **Что изменил `mutmut` (`mutmut show`):**
  ```diff
      if code != params.promo_code:
  -       raise RuleViolation("promo_code", "Такого промокода нет")
  +       raise RuleViolation(None, "Такого промокода нет")            # mutmut_6
  +       raise RuleViolation("XXpromo_codeXX", "Такого промокода нет") # mutmut_10
  ```
* **Почему тесты этого не заметили:** тест на ввод несуществующего промокода проверял тип исключения и текст сообщения, но игнорировал первый аргумент конструктора (`field`), по которому API формирует детализированный ответ об ошибке.
* **Принятое решение:** в негативную проверку `promo_applies` добавлено утверждение `assert exc_info.value.field == "promo_code"`. Оба мутанта перешли в статус `killed`.

---

### 3. `bookshop.pricing.x_loyalty_percent__mutmut_11` и `bookshop.pricing.x_loyalty_percent__mutmut_15`
* **Что изменил `mutmut` (`mutmut show`):**
  ```diff
          case "gold":
              return params.gold_pct
  -   raise RuleViolation("loyalty", f"Неизвестный уровень карты: {level}")
  +   raise RuleViolation(None, f"Неизвестный уровень карты: {level}")            # mutmut_11
  +   raise RuleViolation("XXloyaltyXX", f"Неизвестный уровень карты: {level}") # mutmut_15
  ```
* **Почему тесты этого не заметили:** аналогично предыдущим случаям, тест на неизвестный уровень программы лояльности не проверял привязку исключения к конкретному полю (`field == "loyalty"`).
* **Принятое решение:** в тест проверки неизвестного уровня карты добавлен `assert exc_info.value.field == "loyalty"`. Оба мутанта перешли в статус `killed`.
