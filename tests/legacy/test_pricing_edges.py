"""Межові юніт-тести для публічного API `legacy.pricing.calculate_order_total`."""

from legacy.pricing import calculate_order_total


def test_empty_items_list_returns_zero_for_local():
    assert calculate_order_total([], "regular", None, "local") == 0.0


def test_zero_quantity_item_is_ignored():
    items = [{"price": 100, "quantity": 0}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_negative_price_and_quantity_are_ignored():
    items = [{"price": -50, "quantity": 2}, {"price": 50, "quantity": -2}]
    assert calculate_order_total(items, "regular", None, "local") == 0.0


def test_single_item_quantity_one_no_discounts():
    items = [{"price": 100, "quantity": 1}]
    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_nine_items_do_not_get_bulk_discount():
    items = [{"price": 50, "quantity": 9}]
    assert calculate_order_total(items, "regular", None, "local") == 450.0


def test_ten_items_get_bulk_discount_exact_boundary():
    items = [{"price": 10, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 95.0


def test_regular_total_exactly_500_gets_no_tier_discount():
    items = [{"price": 100, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "local") == 500.0


def test_regular_total_above_500_gets_5_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "regular", None, "local") == 570.0


def test_regular_total_exactly_1000_gets_medium_discount_only():
    items = [{"price": 200, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "local") == 950.0


def test_regular_total_above_1000_gets_10_percent_discount():
    items = [{"price": 300, "quantity": 4}]
    assert calculate_order_total(items, "regular", None, "local") == 1080.0


def test_vip_total_above_500_gets_10_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "vip", None, "local") == 540.0


def test_staff_total_above_500_gets_15_percent_discount():
    items = [{"price": 100, "quantity": 6}]
    assert calculate_order_total(items, "staff", None, "local") == 510.0


def test_staff_total_above_1000_gets_20_percent_discount():
    items = [{"price": 300, "quantity": 4}]
    assert calculate_order_total(items, "staff", None, "local") == 960.0


def test_welcome_promo_applies_5_percent_discount():
    items = [{"price": 100, "quantity": 2}]
    assert calculate_order_total(items, "regular", "WELCOME", "local") == 190.0


def test_spring_promo_at_exact_300_does_not_apply():
    items = [{"price": 100, "quantity": 3}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 300.0


def test_spring_promo_above_300_subtracts_50():
    items = [{"price": 100, "quantity": 4}]
    assert calculate_order_total(items, "regular", "SPRING", "local") == 350.0


def test_unknown_promo_code_has_no_effect():
    items = [{"price": 100, "quantity": 2}]
    assert calculate_order_total(items, "regular", "INVALID", "local") == 200.0


def test_national_delivery_at_exact_800_costs_60():
    items = [{"price": 100, "quantity": 8}]
    assert calculate_order_total(items, "guest", None, "national") == 860.0


def test_national_delivery_above_800_is_free():
    items = [{"price": 801, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "national") == 801.0


def test_international_delivery_at_exact_800_costs_150():
    items = [{"price": 100, "quantity": 8}]
    assert calculate_order_total(items, "guest", None, "international") == 950.0


def test_international_delivery_above_800_costs_100():
    items = [{"price": 200, "quantity": 5}]
    assert calculate_order_total(items, "regular", None, "international") == 1050.0
