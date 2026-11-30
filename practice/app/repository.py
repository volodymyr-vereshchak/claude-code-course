"""Доступ к данным: схема, заказы, промокоды."""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT NOT NULL,
    subtotal_cents INTEGER NOT NULL,
    discount_percent INTEGER NOT NULL DEFAULT 0,
    total_cents INTEGER NOT NULL,
    promo_code TEXT
);
CREATE TABLE IF NOT EXISTS order_items (
    order_id INTEGER NOT NULL REFERENCES orders(id),
    sku TEXT NOT NULL,
    price_cents INTEGER NOT NULL,
    qty INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS promo_codes (
    code TEXT PRIMARY KEY,
    percent INTEGER NOT NULL
);
"""

SEED_PROMOS = [("SAVE10", 10), ("WELCOME", 5), ("HALF", 50)]


@dataclass(frozen=True)
class Promo:
    code: str
    percent: int


def init_schema(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.executemany("INSERT OR IGNORE INTO promo_codes(code, percent) VALUES (?, ?)", SEED_PROMOS)
    conn.commit()


def find_promo(conn: sqlite3.Connection, code: str) -> Promo | None:
    row = conn.execute("SELECT code, percent FROM promo_codes WHERE code = ?", (code,)).fetchone()
    if row is None:
        return None
    return Promo(code=row["code"], percent=row["percent"])


def insert_order(
    conn: sqlite3.Connection,
    *,
    customer: str,
    items: list[tuple[str, int, int]],
    subtotal_cents: int,
    discount_percent: int,
    total_cents: int,
    promo_code: str | None,
) -> int:
    cur = conn.execute(
        "INSERT INTO orders(customer, subtotal_cents, discount_percent, total_cents, promo_code)"
        " VALUES (?, ?, ?, ?, ?)",
        (customer, subtotal_cents, discount_percent, total_cents, promo_code),
    )
    order_id = cur.lastrowid
    assert order_id is not None
    conn.executemany(
        "INSERT INTO order_items(order_id, sku, price_cents, qty) VALUES (?, ?, ?, ?)",
        [(order_id, sku, price, qty) for sku, price, qty in items],
    )
    conn.commit()
    return order_id


def get_order(conn: sqlite3.Connection, order_id: int) -> dict[str, object] | None:
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None
    items = conn.execute(
        "SELECT sku, price_cents, qty FROM order_items WHERE order_id = ?", (order_id,)
    ).fetchall()
    order = dict(row)
    order["items"] = [dict(i) for i in items]
    return order


def list_orders(conn: sqlite3.Connection, page: int, size: int) -> list[dict[str, object]]:
    offset = page * size
    rows = conn.execute(
        "SELECT * FROM orders ORDER BY id LIMIT ? OFFSET ?", (size, offset)
    ).fetchall()
    return [dict(r) for r in rows]
