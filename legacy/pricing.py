"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_TOTAL_THRESHOLD = 1000
MEDIUM_TOTAL_THRESHOLD = 500

CUSTOMER_DISCOUNTS = {
    "regular": (0.1, 0.05),
    "vip": (0.15, 0.1),
    "staff": (0.2, 0.15),
}

PROMO_WELCOME = "WELCOME"
PROMO_WELCOME_RATE = 0.05
PROMO_SPRING = "SPRING"
PROMO_SPRING_MIN_TOTAL = 300
PROMO_SPRING_AMOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DISCOUNTED_DELIVERY_FEE = 100
INTERNATIONAL_STANDARD_DELIVERY_FEE = 150


def _calculate_subtotal(items: list[dict]) -> float:
    """Обчислює базову суму замовлення з урахуванням гуртової знижки на позицію."""
    total = 0.0
    for item in items:
        quantity = item["quantity"]
        price = item["price"]
        if quantity <= 0 or price <= 0:
            continue
        line = price * quantity
        if quantity >= BULK_QUANTITY_THRESHOLD:
            line -= line * BULK_DISCOUNT_RATE
        total += line
    return total


def _apply_customer_discount(total: float, customer_type: str) -> float:
    """Застосовує знижку залежно від типу клієнта та суми замовлення."""
    rates = CUSTOMER_DISCOUNTS.get(customer_type)
    if rates is None:
        return total
    high_rate, medium_rate = rates
    if total > HIGH_TOTAL_THRESHOLD:
        return total - total * high_rate
    if total > MEDIUM_TOTAL_THRESHOLD:
        return total - total * medium_rate
    return total


def _apply_promo_code(total: float, promo_code: str | None) -> float:
    """Застосовує промокод, якщо умови його дії виконано."""
    if promo_code == PROMO_WELCOME:
        return total - total * PROMO_WELCOME_RATE
    if promo_code == PROMO_SPRING and total > PROMO_SPRING_MIN_TOTAL:
        return total - PROMO_SPRING_AMOUNT
    return total


def _calculate_delivery(total: float, region: str) -> float:
    """Повертає вартість доставки залежно від регіону та суми після знижок."""
    if region == "local":
        return 0
    if region == "national":
        return 0 if total > FREE_DELIVERY_THRESHOLD else NATIONAL_DELIVERY_FEE
    if total > FREE_DELIVERY_THRESHOLD:
        return INTERNATIONAL_DISCOUNTED_DELIVERY_FEE
    return INTERNATIONAL_STANDARD_DELIVERY_FEE


def calculate_order_total(items, customer_type, promo_code, region):
    """Повертає фінальну вартість замовлення з урахуванням усіх знижок і доставки."""
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_code(total, promo_code)
    total += _calculate_delivery(total, region)
    return round(max(total, 0), 2)
