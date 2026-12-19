# Diagram sekwencji UML: pytanie o zamówienie → narzędzie → odpowiedź

Co dzieje się od pytania klienta do odpowiedzi w [workflow testowym](001-test-model-tool.json). Dane są syntetyczne.

```mermaid
sequenceDiagram
    autonumber
    actor K as Klient
    participant C as :ChatInput
    participant A as :OrderAgent
    participant M as :ClaudeHaiku
    participant T as :GetOrderStatus

    K->>C: „Jaki jest status zamówienia ZAM-1001?”
    C->>A: chatInput
    A->>M: instrukcja, pytanie, opis narzędzia
    M--)A: prośba o get_order_status z order_id
    A->>T: order_id = "ZAM-1001"
    alt zamówienie istnieje
        T--)A: status, data dostarczenia, kwota
    else brak zamówienia, np. ZAM-9999
        T--)A: error = order_not_found
    end
    A->>M: wszystko z kroku 3, prośba modelu i wynik narzędzia
    M--)A: odpowiedź po polsku
    A--)K: odpowiedź
```

| Krok | Kto | Po co |
|---|---|---|
| 3 | n8n | model dostaje nazwę, opis i argument narzędzia, nigdy kod |
| 4 | model | sam decyduje, czy i z jakim numerem użyć narzędzia |
| 5 | n8n | kod narzędzia uruchamia n8n, nie model |
| 8 | n8n | API nie pamięta poprzedniego zapytania, więc idzie całość od nowa |

## Kod narzędzia

```javascript
// Dane syntetyczne: to tylko test modelu i narzędzia, prawdziwe API powstanie w etapie 2
const orders = { 'ZAM-1001': { status: 'dostarczone', delivered_at: '2026-12-10', amount_pln: 249 } };
const id = String(typeof query === 'string' ? query : query.order_id).trim().toUpperCase();
return JSON.stringify(orders[id] ? { order_id: id, ...orders[id] } : { order_id: id, error: 'order_not_found' });
```
