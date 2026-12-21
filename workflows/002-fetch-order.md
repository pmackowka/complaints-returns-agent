# Diagram sekwencji UML: pobranie zamówienia z testowego API

Co dzieje się od wywołania [workflow](002-fetch-order.json) z numerem zamówienia do wyniku. Dane są syntetyczne.

```mermaid
sequenceDiagram
    autonumber
    participant W as :Wywołujący
    participant S as :Start
    participant G as :GetOrder
    participant A as :OrdersApi
    participant C as :ClassifyResult

    W->>S: order_id = "ZAM-1005"
    S->>G: order_id
    G->>A: GET /orders/ZAM-1005 z nagłówkiem X-API-Key (numer bez spacji, wielkimi literami)
    alt klucz poprawny, zamówienie istnieje
        A--)G: 200, dane zamówienia
    else brak zamówienia, np. ZAM-9999
        A--)G: 404
    else błędny klucz
        A--)G: 401
    else awaria systemu zamówień, np. ZAM-5000
        A--)G: 500
    else API niedostępne albo przekroczenie czasu
        A--xG: brak odpowiedzi
    end
    G->>C: kod odpowiedzi i treść
    C--)W: outcome, status_code, order, detail
```

| Kod | outcome | Znaczenie |
|---|---|---|
| 200 | `ok` | zamówienie w polu `order` |
| 404 | `order_not_found` | brak zamówienia |
| 401 | `auth_error` | brak albo błędny klucz API |
| inne | `api_error` | awaria po stronie API |
| brak odpowiedzi | `api_error` | API niedostępne, `status_code` = 0, bez surowych danych błędu |

| Krok | Kto | Po co |
|---|---|---|
| 3 | n8n | klucz dodaje credential `Orders API key`, wartości nie ma w workflow ani w eksporcie |
| 4–8 | API | kody inne niż 2xx nie przerywają workflow dzięki `neverError`, a błąd techniczny przechodzi dalej dzięki ustawieniu „Continue” w węźle |
| 10 | n8n | wynik jest danymi także przy błędzie technicznym, więc agent może zareagować na każdy przypadek |
