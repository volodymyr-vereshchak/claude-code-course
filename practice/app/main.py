"""orders-service: учебный API заказов."""

from __future__ import annotations

import os

from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

from app import pricing, repository
from app.db import ConnectionPool, PoolTimeoutError
from app.observability import logger, setup_logging, trace_middleware


class Item(BaseModel):
    sku: str
    price_cents: int
    qty: int


class OrderIn(BaseModel):
    customer: str
    items: list[Item]
    promo_code: str | None = None


class OrderOut(BaseModel):
    id: int
    subtotal_cents: int
    discount_percent: int
    total_cents: int


def create_app(dsn: str | None = None, pool_size: int = 5) -> FastAPI:
    setup_logging()
    pool = ConnectionPool(dsn or os.environ.get("ORDERS_DB", "orders.db"), size=pool_size)
    with pool.connection() as conn:
        repository.init_schema(conn)

    app = FastAPI(title="orders-service")
    app.middleware("http")(trace_middleware)
    app.state.pool = pool

    @app.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "pool_free": pool.available()}

    @app.post("/orders", status_code=201, response_model=OrderOut)
    def create_order(body: OrderIn, request: Request) -> OrderOut:
        try:
            conn = pool.acquire()
        except PoolTimeoutError:
            logger.error(
                "pool exhausted",
                extra={"ctx": {"trace_id": request.state.trace_id, "pool_free": 0}},
            )
            raise HTTPException(503, "database busy") from None

        promo = None
        if body.promo_code:
            promo = repository.find_promo(conn, body.promo_code)
            if promo is None:
                raise HTTPException(422, "unknown promo code")

        try:
            items = [(i.sku, i.price_cents, i.qty) for i in body.items]
            sub = pricing.subtotal(items)
            percent = promo.percent if promo else 0
            total = pricing.apply_discount(sub, percent)
            order_id = repository.insert_order(
                conn,
                customer=body.customer,
                items=items,
                subtotal_cents=sub,
                discount_percent=percent,
                total_cents=total,
                promo_code=promo.code if promo else None,
            )
        finally:
            pool.release(conn)

        return OrderOut(
            id=order_id, subtotal_cents=sub, discount_percent=percent, total_cents=total
        )

    @app.get("/orders/{order_id}")
    def get_order(order_id: int) -> dict[str, object]:
        with pool.connection() as conn:
            order = repository.get_order(conn, order_id)
        if order is None:
            raise HTTPException(404, "order not found")
        return order

    @app.get("/orders")
    def list_orders(page: int = 1, size: int = 20) -> dict[str, object]:
        with pool.connection() as conn:
            orders = repository.list_orders(conn, page, size)
        return {"page": page, "size": size, "items": orders}

    return app
