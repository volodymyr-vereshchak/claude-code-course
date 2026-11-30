from fastapi.testclient import TestClient


def test_health(client: TestClient) -> None:
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_create_order_without_promo(client: TestClient) -> None:
    resp = client.post(
        "/orders",
        json={
            "customer": "alice",
            "items": [{"sku": "A-1", "price_cents": 1500, "qty": 2}],
        },
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["subtotal_cents"] == 3000
    assert body["total_cents"] == 3000


def test_create_order_with_promo(client: TestClient) -> None:
    resp = client.post(
        "/orders",
        json={
            "customer": "bob",
            "items": [{"sku": "B-1", "price_cents": 1000, "qty": 1}],
            "promo_code": "SAVE10",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["total_cents"] == 900


def test_unknown_promo_is_rejected(client: TestClient) -> None:
    resp = client.post(
        "/orders",
        json={
            "customer": "eve",
            "items": [{"sku": "C-1", "price_cents": 100, "qty": 1}],
            "promo_code": "NOPE",
        },
    )
    assert resp.status_code == 422


def test_get_order(client: TestClient) -> None:
    created = client.post(
        "/orders",
        json={"customer": "carol", "items": [{"sku": "D-1", "price_cents": 250, "qty": 4}]},
    ).json()
    resp = client.get(f"/orders/{created['id']}")
    assert resp.status_code == 200
    assert resp.json()["items"][0]["sku"] == "D-1"


def test_list_orders(client: TestClient) -> None:
    client.post(
        "/orders",
        json={"customer": "dan", "items": [{"sku": "E-1", "price_cents": 100, "qty": 1}]},
    )
    resp = client.get("/orders")
    assert resp.status_code == 200
