import json
import os
import secrets
from datetime import date
from pathlib import Path
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field

DATA = json.loads((Path(__file__).parent / "data" / "orders.json").read_text(encoding="utf-8"))
ORDERS = {order["order_id"]: order for order in DATA["orders"]}


class Item(BaseModel):
    item_id: str
    name: str
    paid_price_gr: int = Field(description="Cena produktu zapłacona po rabatach, w groszach.")
    list_price_gr: int | None = Field(default=None, description="Cena produktu przed rabatami, w groszach.")
    exclusion: Literal["sealed_hygiene", "custom_made"] | None = Field(
        default=None,
        description=(
            "Rodzaj produktu. sealed_hygiene wyklucza zwrot dopiero po otwarciu opakowania "
            "higienicznego po dostawie. custom_made zawsze wyklucza zwrot."
        ),
    )


class OrderReturn(BaseModel):
    return_id: str
    item_ids: list[str]
    status: Literal["received", "inspected_ok", "inspected_issue"] = Field(
        description=(
            "received oznacza przyjęcie paczki przed oględzinami, inspected_ok oznacza zgodność "
            "po oględzinach, a inspected_issue oznacza stwierdzoną niezgodność."
        )
    )
    amount_gr: int = Field(
        description=(
            "Kwota wypłaty w groszach. Zawiera należny zwrot kosztu dostawy. "
            "Nie jest wartością produktów liczoną do progu 100 zł."
        )
    )


class Order(BaseModel):
    order_id: str
    email: str
    status: Literal["delivered", "shipped"]
    delivered_at: date | None
    delivery_paid_gr: int = Field(description="Koszt dostawy zapłacony przez klienta, w groszach.")
    cheapest_delivery_gr: int = Field(description="Koszt najtańszej dostawy w ofercie sklepu, w groszach.")
    items: list[Item]
    returns: list[OrderReturn]


class Error(BaseModel):
    detail: str


app = FastAPI(
    title="Testowe API zamówień",
    description="Tylko odczyt, wyłącznie syntetyczne dane. Kwoty w groszach.",
    version="1.0.0",
)
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_api_key(key: str | None = Depends(api_key_header)) -> None:
    expected = os.environ.get("ORDERS_API_KEY", "")
    if not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Brak lub błędny klucz API")


@app.get(
    "/orders/{order_id}",
    response_model=Order,
    dependencies=[Depends(require_api_key)],
    summary="Pobierz zamówienie",
    responses={
        401: {"model": Error, "description": "Brak lub błędny klucz API"},
        404: {"model": Error, "description": "Nie ma takiego zamówienia"},
        500: {"model": Error, "description": "Symulowany błąd systemu zamówień"},
    },
)
def get_order(order_id: str):
    if order_id in DATA["error_order_ids"]:
        raise HTTPException(status_code=500, detail="Błąd systemu zamówień")
    order = ORDERS.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail="Nie znaleziono zamówienia")
    return {**order, "cheapest_delivery_gr": DATA["cheapest_delivery_gr"]}


# GET /orders/ZAM-1005 + nagłówek X-API-Key
#        │
#        ▼
# ┌──────────────────────────────────────────┐
# │ main.py: require_api_key                 │
# │ klucz z nagłówka == ORDERS_API_KEY ?     │
# │ brak, pusty albo inny ──► 401            │
# └──────────────────────────────────────────┘
#        │ tak
#        ▼
# ┌──────────────────────────────────────────┐
# │ main.py: get_order("ZAM-1005")           │
# │ w error_order_ids (ZAM-5000) ──► 500     │
# │ brak w orders.json (ZAM-9999) ──► 404    │
# │ znaleziono ──► dokłada                   │
# │ cheapest_delivery_gr = 1299              │
# └──────────────────────────────────────────┘
#        │
#        ▼
# ┌──────────────────────────────────────────┐
# │ response_model=Order                     │
# │ zostają tylko pola modelu                │
# │ pole scenario znika z odpowiedzi         │
# └──────────────────────────────────────────┘
#        │
#        ▼
# 200 {"order_id":"ZAM-1005","status":"delivered",
#      "delivered_at":"2026-12-09","delivery_paid_gr":1499,
#      "cheapest_delivery_gr":1299,
#      "items":[{"item_id":"1005-1",...,"paid_price_gr":9000}],
#      "returns":[]}
#
# Kody odpowiedzi:
# 200  zamówienie znalezione, klucz poprawny.
# 401  brak, pusty lub zły klucz API (także gdy serwer nie ma ustawionego klucza).
# 404  nie ma takiego zamówienia (albo takiego adresu).
# 500  symulowana awaria systemu zamówień (numery z error_order_ids).
# 405  inna metoda niż GET, bo API jest tylko do odczytu.
# 307  przekierowanie z adresu z ukośnikiem na końcu na adres bez niego.
