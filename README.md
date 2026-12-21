# Agent obsługi zwrotów i reklamacji

Buduję w n8n agenta do obsługi zwrotów e-commerce po polsku. Działają już testowe API zamówień z testami oraz dwa osobne workflow. Pierwszy sprawdza model i narzędzie, drugi pobiera zamówienie z API. Gotowe są też diagramy i regulamin. Połączenie tych elementów w agenta i jego ewaluacja są w planie. Wszystkie dane klientów są syntetyczne.

> **Status: projekt w budowie.** Ten plik rośnie razem z projektem. Sekcje oznaczone „do uzupełnienia” czekają na wyniki kolejnych etapów, a liczb, których jeszcze nie zmierzyłem, nie podaję.

## Zakres

| Wersja | Zakres | Stan |
|---|---|---|
| 1 | zwroty e-commerce: diagramy procesu, baza wiedzy, testowe API, agent, klasyfikacja zgłoszeń „zwrot / inne”, ewaluacja, obserwowalność | w trakcie |
| 2 | reklamacje bankowe, router między zwrotami a reklamacjami, izolacja gałęzi, regresja zwrotów | nie rozpoczęta |

Poza zakresem: publikacja produkcyjna, prawdziwe dane osobowe i operacje finansowe, własny frontend, fine-tuning, LangChain, Kubernetes.

## Zasada działania agenta zwrotów

| Element | Stan |
|---|---|
| Diagramy BPMN i UML oraz regulamin zwrotów | Gotowe |
| Testowe API zamówień i testy API | Działają |
| Workflow 001 | Działa test modelu i narzędzia ze stałymi danymi jednego zamówienia |
| Workflow 002 | Działa pobieranie zamówienia z testowego API |
| Agent zwrotów w n8n i reguła progu 100 zł w kodzie | Planowane |
| Indeksowanie regulaminu i cytowanie jego fragmentów | Planowane |
| Ewaluacja agenta | Planowana |

**Docelowy przebieg**

- Agent zbierze brakujące dane, pobierze zamówienie z API i zacytuje regulamin.
- Reguła w kodzie zatwierdzi zwrot do 100 zł włącznie. Do progu wliczy wartość produktów ze wszystkich zwrotów z zamówienia, bez kosztu dostawy.
- Powyżej 100 zł, po terminie, przy niekompletnych danych albo przy produktach wyłączonych ze zwrotu zdecyduje człowiek.
- Magazyn sprawdzi każdą paczkę. Przelew zawsze wykona człowiek.
- Przy niejasnym lub mieszanym zgłoszeniu agent poprosi o doprecyzowanie albo przekaże sprawę człowiekowi.

## Architektura

Workflow 001 i 002 działają osobno. Diagram pokazuje planowane połączenie modelu, API i regulaminu w jednym agencie.

```mermaid
flowchart LR
    K[Klient] -->|zgłoszenie po polsku| N[n8n: agent zwrotów]
    N <-->|instrukcja, narzędzie| M[Claude Haiku 5.5]
    N -->|GET /orders/id z kluczem| A[orders-api: FastAPI]
    A --> D[(orders.json: dane syntetyczne)]
    R[regulamin zwrotów] -->|fragmenty do cytowania| N
```

| Element | Technologia | Gdzie |
|---|---|---|
| Środowisko testowe i workflow 001 oraz 002 | n8n 3.6.8 w Dockerze | `docker-compose.yml`, `workflows/` |
| Model | `claude-haiku-5-5` przez Anthropic API | credential w n8n |
| Testowe API zamówień | FastAPI, uvicorn, tylko odczyt | `api/` |
| Baza wiedzy | regulamin zwrotów w Markdown | `knowledge/returns/` |

Indeksowanie regulaminu z lokalnymi embeddingami (Ollama) jest w planie.

## Struktura repozytorium

| Ścieżka | Zawartość |
|---|---|
| `diagrams/returns/` | procesy BPMN zwrotu: stan obecny (`as-is`) i docelowy (`to-be`), pliki `.bpmn` i `.svg` |
| `uml-diagram-sekwencji.md` | diagram sekwencji: kto z kim rozmawia podczas zwrotu |
| `uml-diagram-stanow.md` | diagram stanów sprawy zwrotu |
| `uml-diagram-przypadkow-uzycia.md` | diagram przypadków użycia: aktorzy i funkcje |
| `knowledge/returns/` | regulamin zwrotów (baza wiedzy agenta) |
| `api/` | testowe API zamówień: kod, dane syntetyczne, testy, Dockerfile |
| `workflows/` | workflow n8n jako JSON z opisem i diagramem sekwencji |

## Uruchomienie lokalne

1. W pliku `.env` w korzeniu repo ustaw `ORDERS_API_KEY` (litery i cyfry, bez znaków specjalnych: Docker Compose traktuje `$` w `.env` jako zmienną).
2. Uruchom usługi: `docker compose up -d`.
3. n8n działa pod `http://127.0.0.1:5680`, a dokumentacja testowego API pod `http://127.0.0.1:5681/docs`.
4. W n8n utwórz credential typu Header Auth z nagłówkiem `X-API-Key` i tą samą wartością.

Testy API (26 przypadków): `cd api && pip install fastapi httpx pytest && pytest`.

## Testowe API zamówień

- Jeden endpoint: `GET /orders/{order_id}`, klucz w nagłówku `X-API-Key`. Kody odpowiedzi: 200, 401 (brak lub błędny klucz), 404 (brak zamówienia), 500 (symulowana awaria).
- Kontrakt OpenAPI generuje FastAPI z kodu `api/main.py` i serwuje pod `/openapi.json`. Kwoty są w groszach.
- Dane: 14 zamówień syntetycznych (`ZAM-1001` do `ZAM-1014`), każde ilustruje inny przypadek, np. próg 100 zł, zwrot częściowy, towar wyłączony ze zwrotu, paczka w drodze.

## Dane i logowanie

- Dane są wyłącznie syntetyczne, a API służy tylko do odczytu.
- Eksporty workflow oczyszczam z sekretów i danych właściciela.
- Zakres logowania agenta i sposób kontroli logów ustalę na etapie projektowania modelu zdarzeń.

## Ograniczenia

- W wersji 1 agent wymaga numeru zamówienia, bo API wyszukuje zamówienia wyłącznie po numerze. Jeden adres e-mail może być przypisany do kilku zamówień, np. ZAM-1002 i ZAM-1012. E-mail ma służyć do późniejszego potwierdzenia tożsamości klienta.
- Diagramy nie modelują wypłaty na podstawie dowodu nadania (§6 ust. 4 [regulaminu](knowledge/returns/return-policy.md)). Proces czeka na paczkę i oględziny. W wersji 1 agent nie pilnuje 14-dniowego terminu wypłaty od zgłoszenia.
- Testowe API zna tylko klucz. W produkcji agent musiałby najpierw potwierdzić klienta (numer zamówienia i e-mail), a sprawdzałby to kod lub API, nie model.
- Agent działa tylko w n8n. Copilot Studio było rozważane i odpadło (brak dostępu do platformy).
- W wersji 1 agent tylko odróżnia zwrot od zgłoszeń innych (te trafiają do człowieka). Reklamacje bankowe i router między dwiema gałęziami powstaną w wersji 2.

## Testy, wyniki i koszt zgłoszenia

Do uzupełnienia: zestaw co najmniej 25 scenariuszy z przypadkami granicznymi, wyniki bazowe, metryki w SQL, koszt jednego zgłoszenia i przykład diagnostyki błędu.

## Licencja

Zobacz plik `LICENSE`.
