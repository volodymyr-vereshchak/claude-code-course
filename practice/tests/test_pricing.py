from app import pricing


def test_subtotal() -> None:
    assert pricing.subtotal([("A", 100, 2), ("B", 50, 3)]) == 350


def test_apply_discount_basic() -> None:
    assert pricing.apply_discount(1000, 10) == 900


def test_apply_zero_discount() -> None:
    assert pricing.apply_discount(1234, 0) == 1234
