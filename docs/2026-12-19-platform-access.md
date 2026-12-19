# Dostęp do platform

Stan na 2026-12-19. Status „niesprawdzone” oznacza, że funkcji nie uruchomiono w tym projekcie.

## Copilot Studio – niedostępne

Projekt realizujemy tylko w n8n.

| Próba | Wynik | Dowód |
|---|---|---|
| Logowanie kontem prywatnym Microsoft | Odrzucone | Komunikat logowania: „Nie możesz się tutaj zalogować za pomocą konta osobistego. Zamiast niego użyj konta służbowego.” [Dokumentacja](https://learn.microsoft.com/en-us/microsoft-copilot-studio/requirements-licensing-subscriptions) wymaga konta służbowego lub szkolnego. |
| Własny tenant przez trial Microsoft 365 Business Basic | Przerwane przed zamówieniem | Formularz wymagał karty płatniczej i identyfikatora podatkowego (NIP albo PESEL). |
| Funkcje Copilot Studio (bazy wiedzy, akcje, ewaluacja, eksport, telemetria) | Niesprawdzone | Brak dostępu do usługi. |

Skutek: brak porównania dwóch implementacji oraz pomiaru czasu budowy i kosztów na drugiej platformie.

## n8n (self-hosted)

| Funkcja | Status | Dowód i ograniczenia |
|---|---|---|
| Instancja projektu w Dockerze | Tak | n8n 3.6.8, `healthz` zwraca 200. Po `docker compose down` i `up` wolumen z kluczem szyfrującym został. |
| Serwer MCP instancji | Tak | Claude Code połączony przez OAuth ze wszystkimi grupami narzędzi; odczyt preferencji, instancji i listy credentiali działa. Utworzenie i uruchomienie workflow działa. [Dokumentacja](https://docs.n8n.io/connect/connect-to-n8n-mcp-server/). |
| Rejestracja instancji (Registered Community) | Tak | Etykieta „Registered” w Plan & usage. |
| Claude Haiku 5.5 w węźle Anthropic | Tak | [Workflow testowy](../workflows/001-test-model-tool.json): dwa przebiegi z narzędziem (zamówienie istniejące i nieistniejące) zakończone sukcesem. Węzeł nie wysłał `temperature`, `top_p` ani `top_k`, których model [nie przyjmuje](https://platform.claude.com/docs/en/models/haiku-5-5/migration-guide). Czy model użył thinking, z logu nie wynika. |
| Light evaluations | Niesprawdzone | Wymóg [darmowej rejestracji](https://github.com/n8n-io/n8n-docs/blob/main/docs/build/integrate-ai/test-and-improve-ai-workflows/run-quick-evaluations.md) jest spełniony, ewaluacji jeszcze nie uruchomiono. |
| Ewaluacje z metrykami | Niesprawdzone | W Registered Community [tylko dla jednego workflow](https://github.com/n8n-io/n8n-docs/blob/main/docs/build/integrate-ai/test-and-improve-ai-workflows/use-metrics-to-measure-quality.md). |
| OpenTelemetry | Niesprawdzone | [Preview od 2.19.0](https://github.com/n8n-io/n8n-docs/blob/main/docs/deploy/host-n8n/keep-n8n-running/trace-executions-with-opentelemetry/README.md); od 3.7.0 spany sub-node'ów są zagnieżdżone pod węzłem, np. AI Agent. |
| Simple Vector Store | Niesprawdzone | [Dane tylko w pamięci, znikają po restarcie, a klucze są wspólne dla całej instancji](https://github.com/n8n-io/n8n-docs/blob/main/docs/integrations/builtin/cluster-nodes/root-nodes/n8n-nodes-langchain.vectorstoreinmemory.md). n8n zaleca go tylko do developmentu. |
| Embeddingi przez Ollamę | Niesprawdzone | Ollama jest zainstalowana, model wybierzemy w etapie 2. |

## Wnioski dla projektu

- Zestaw testowy uruchamiamy własnym, powtarzalnym workflow i nie opieramy pomiaru na ewaluacjach z metrykami.
- Bazę wektorową wybieramy w etapie 2; wspólne klucze Simple Vector Store to ryzyko dla izolacji gałęzi.
- Instancja jest przypięta do 3.6.8, ostatniego stabilnego wydania. Zagnieżdżone spany sub-node'ów (od 3.7.0) nie są w niej dostępne.
