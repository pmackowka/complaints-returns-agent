# 001 — test modelu i narzędzia

Diagram sekwencji UML dla [workflow testowego](001-test-model-tool.json). Dane są syntetyczne.

![Diagram sekwencji: pytanie o zamówienie, wywołanie narzędzia i odpowiedź](001-test-model-tool.png)

<details>
<summary>Źródło diagramu (Mermaid)</summary>

```mermaid
sequenceDiagram
    %% icon Chat input: chat
    %% icon Order agent: agent
    %% icon Claude Haiku: anthropic
    %% icon get_order_status: code
    autonumber
    actor U as Użytkownik
    participant C as Chat input
    participant A as Order agent
    participant M as Claude Haiku<br/>(model)
    participant T as get_order_status<br/>(narzędzie)

    U->>C: „Jaki jest status zamówienia ZAM-1001?”
    C->>A: chatInput

    A->>M: instrukcja + pytanie + opis narzędzia<br/>(nazwa, opis, argument order_id)
    M-->>A: prośba: uruchom get_order_status<br/>z order_id = "ZAM-1001"

    A->>T: query.order_id = "ZAM-1001"
    Note over T: kod JavaScript szuka numeru<br/>w słowniku orders

    alt zamówienie istnieje
        T-->>A: order_id, status, delivered_at, amount_pln
    else brak zamówienia (np. ZAM-9999)
        T-->>A: order_id, error = order_not_found
    end

    A->>M: wszystko z kroku 3<br/>+ prośba modelu + wynik narzędzia
    M-->>A: odpowiedź po polsku
    A-->>U: odpowiedź
```

</details>

## Kod narzędzia

Model tego kodu nie widzi. Dostaje tylko nazwę narzędzia, opis i argument.

```javascript
// Dane syntetyczne: to tylko test modelu i narzędzia, prawdziwe API powstanie w etapie 2
const orders = { 'ZAM-1001': { status: 'dostarczone', delivered_at: '2026-12-10', amount_pln: 249 } };
const id = String(typeof query === 'string' ? query : query.order_id).trim().toUpperCase();
return JSON.stringify(orders[id] ? { order_id: id, ...orders[id] } : { order_id: id, error: 'order_not_found' });
```
