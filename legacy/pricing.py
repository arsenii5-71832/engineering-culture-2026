"""Розрахунок вартості замовлення.

Модуль дістався разом із проєктом від попередньої команди. Він працює: тести
в `tests/legacy/` фіксують його поточну поведінку. Рефакторити цей модуль ви
будете на ЛР3, і ті самі тести мають лишитись зеленими без жодної правки.
"""

BULK_QUANTITY_THRESHOLD = 10
BULK_DISCOUNT_RATE = 0.05

HIGH_TOTAL_THRESHOLD = 1000
MEDIUM_TOTAL_THRESHOLD = 500

REGULAR_HIGH_DISCOUNT = 0.1
REGULAR_MEDIUM_DISCOUNT = 0.05
VIP_HIGH_DISCOUNT = 0.15
VIP_MEDIUM_DISCOUNT = 0.1
STAFF_HIGH_DISCOUNT = 0.2
STAFF_MEDIUM_DISCOUNT = 0.15

PROMO_WELCOME = "WELCOME"
PROMO_WELCOME_RATE = 0.05
PROMO_SPRING = "SPRING"
PROMO_SPRING_MIN_TOTAL = 300
PROMO_SPRING_AMOUNT = 50

FREE_DELIVERY_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
INTERNATIONAL_DISCOUNTED_DELIVERY_FEE = 100
INTERNATIONAL_STANDARD_DELIVERY_FEE = 150


def calculate_order_total(items, customer_type, promo_code, region):
    total = 0
    for item in items:
        if item["quantity"] > 0:
            if item["price"] > 0:
                line = item["price"] * item["quantity"]
                if item["quantity"] >= BULK_QUANTITY_THRESHOLD:
                    line = line - line * BULK_DISCOUNT_RATE
                total = total + line

    if customer_type == "regular":
        if total > HIGH_TOTAL_THRESHOLD:
            total = total - total * REGULAR_HIGH_DISCOUNT
        elif total > MEDIUM_TOTAL_THRESHOLD:
            total = total - total * REGULAR_MEDIUM_DISCOUNT
    elif customer_type == "vip":
        if total > HIGH_TOTAL_THRESHOLD:
            total = total - total * VIP_HIGH_DISCOUNT
        elif total > MEDIUM_TOTAL_THRESHOLD:
            total = total - total * VIP_MEDIUM_DISCOUNT
    elif customer_type == "staff":
        if total > HIGH_TOTAL_THRESHOLD:
            total = total - total * STAFF_HIGH_DISCOUNT
        elif total > MEDIUM_TOTAL_THRESHOLD:
            total = total - total * STAFF_MEDIUM_DISCOUNT

    if promo_code == PROMO_WELCOME:
        total = total - total * PROMO_WELCOME_RATE
    if promo_code == PROMO_SPRING:
        if total > PROMO_SPRING_MIN_TOTAL:
            total = total - PROMO_SPRING_AMOUNT

    if region == "local":
        delivery = 0
    elif region == "national":
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = 0
        else:
            delivery = NATIONAL_DELIVERY_FEE
    else:
        if total > FREE_DELIVERY_THRESHOLD:
            delivery = INTERNATIONAL_DISCOUNTED_DELIVERY_FEE
        else:
            delivery = INTERNATIONAL_STANDARD_DELIVERY_FEE

    total = total + delivery
    if total < 0:
        total = 0
    return round(total, 2)
