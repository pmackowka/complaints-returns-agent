import pytest
from fastapi.testclient import TestClient

from main import DATA, Order, app

KEY = "test-key"
HEADERS = {"X-API-Key": KEY}
ORDER_IDS = [order["order_id"] for order in DATA["orders"]]


@pytest.fixture(autouse=True)
def server_key(monkeypatch):
    monkeypatch.setenv("ORDERS_API_KEY", KEY)


@pytest.fixture
def client():
    return TestClient(app)


@pytest.mark.parametrize("order_id", ORDER_IDS)
def test_every_order_returns_200_with_only_model_fields(client, order_id):
    response = client.get(f"/orders/{order_id}", headers=HEADERS)
    assert response.status_code == 200
    assert set(response.json()) == set(Order.model_fields)


def test_order_1005_has_paid_and_cheapest_delivery(client):
    body = client.get("/orders/ZAM-1005", headers=HEADERS).json()
    assert body["delivery_paid_gr"] == 1499
    assert body["cheapest_delivery_gr"] == 1299
    assert body["items"][0]["paid_price_gr"] == 9000


def test_shipped_order_has_no_delivery_date(client):
    body = client.get("/orders/ZAM-1011", headers=HEADERS).json()
    assert body["status"] == "shipped"
    assert body["delivered_at"] is None


@pytest.mark.parametrize(
    "headers",
    [{}, {"X-API-Key": ""}, {"X-API-Key": "wrong"}, {"X-API-Key": "zażółć".encode()}],
)
def test_missing_or_bad_key_returns_401(client, headers):
    assert client.get("/orders/ZAM-1001", headers=headers).status_code == 401


def test_server_without_key_rejects_everything(client, monkeypatch):
    monkeypatch.delenv("ORDERS_API_KEY")
    assert client.get("/orders/ZAM-1001", headers=HEADERS).status_code == 401
    monkeypatch.setenv("ORDERS_API_KEY", "")
    assert client.get("/orders/ZAM-1001", headers={"X-API-Key": ""}).status_code == 401


def test_unknown_order_returns_404(client):
    assert client.get("/orders/ZAM-9999", headers=HEADERS).status_code == 404


def test_simulated_failure_returns_500(client):
    assert client.get("/orders/ZAM-5000", headers=HEADERS).status_code == 500


def test_key_is_checked_before_order_lookup(client):
    assert client.get("/orders/ZAM-9999").status_code == 401
    assert client.get("/orders/ZAM-5000").status_code == 401


def test_only_get_is_allowed(client):
    assert client.post("/orders/ZAM-1001", headers=HEADERS).status_code == 405
    assert client.delete("/orders/ZAM-1001", headers=HEADERS).status_code == 405


# pytest (z katalogu api/)
#        │
#        ▼
# ┌──────────────────────────────────────────┐
# │ test_main.py                             │
# │ fixture server_key: ORDERS_API_KEY =     │
# │ "test-key" (tylko na czas testu)         │
# └──────────────────────────────────────────┘
#        │ TestClient(app) woła main.py bez serwera
#        ▼
# ┌──────────────────────────────────────────┐
# │ main.py: app                             │
# │ GET /orders/ZAM-1005, X-API-Key          │
# │ ──► orders.json ──► response_model       │
# └──────────────────────────────────────────┘
#        │
#        ▼
# ┌──────────────────────────────────────────┐
# │ asercje                                  │
# │ 14 zamówień: 200, pola = model Order     │
# │ ZAM-1005: dostawa 1499 i najtańsza 1299  │
# │ zły klucz: 401, ZAM-9999: 404,           │
# │ ZAM-5000: 500, POST: 405                 │
# └──────────────────────────────────────────┘
#        │
#        ▼
# 25 passed (14 zamówień + 11 pozostałych przypadków)
