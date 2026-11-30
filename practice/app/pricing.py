"""Расчёт сумм заказа. Все суммы — в копейках (int)."""

from __future__ import annotations


def subtotal(items: list[tuple[str, int, int]]) -> int:
    """Сумма позиций: (sku, price_cents, qty)."""
    return sum(price * qty for _sku, price, qty in items)


def apply_discount(total_cents: int, percent: int) -> int:
    """Применяет скидку в процентах и округляет до копейки."""
    return round(total_cents * (100 - percent) / 100)
