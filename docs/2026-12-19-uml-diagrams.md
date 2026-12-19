# Jak tworzymy diagramy UML

Instrukcja dla agentów pracujących w tym repo. Wzorzec: [diagram workflow 001](../workflows/001-test-model-tool.md).

![Wzorcowy diagram sekwencji](../workflows/001-test-model-tool.png)

## Który diagram

| Pytanie | Diagram |
|---|---|
| Kto do kogo co wysyła i w jakiej kolejności? | UML sekwencji |
| Z czego składa się system? | UML komponentów |
| Jak przebiega sprawa i kto decyduje? | BPMN (nie UML) |

## Pliki

- Diagram workflow: `workflows/NNN-nazwa.md` i `.png`, z tą samą nazwą co eksport `.json`.
- Diagram bez workflow: `docs/RRRR-MM-DD-nazwa.md` i `.png`.
- Układ pliku `.md`: tytuł, jedno zdanie wstępu z informacją, że dane są syntetyczne, obraz PNG, zwinięte źródło (`<details>`), potem kod, który diagram streszcza, z dopiskiem, czego model nie widzi.
- Źródłem prawdy jest blok Mermaid. PNG zawsze generuje skrypt, nie poprawiamy go ręcznie.

## Reguły diagramu sekwencji

- `autonumber`, żeby można było pytać o konkretny krok.
- Człowiek jako `actor` (ludzik, bez ikony).
- Uczestnicy nazwani tak jak węzły n8n; rola w nawiasie, np. `Claude Haiku<br/>(model)`.
- Prośba: strzałka ciągła `->>`. Odpowiedź: przerywana `-->>`.
- Zawsze pokazujemy ścieżkę błędu, w ramce `alt` / `else`.
- `Note over` mówi prostym zdaniem, co robi kod.
- Opisy strzałek krótkie, po polsku; długie łamane przez `<br/>`.
- Tylko dane syntetyczne. Repo jest publiczne: bez ścieżek lokalnych, e-maili i ID zasobów.

## Ikony

Każdy kwadrat węzła n8n ma ikonę z canvasa. W bloku Mermaid, pod `sequenceDiagram`, dodaj po jednej linii na węzeł:

```text
%% icon Chat input: chat
```

Po lewej fragment napisu w kwadracie, po prawej nazwa pliku z `scripts/icons/` bez `.png`. Dostępne: `chat`, `agent`, `anthropic`, `code`.

Nowa ikona: otwórz workflow w n8n przez Claude in Chrome, zrób `zoom` z `save_to_disk` na kwadrat około 48×48 px wokół ikony węzła (bez napisu pod nim) i skopiuj wynik do `scripts/icons/<nazwa>.png`.

## Renderowanie i kontrola

```sh
python3 -B scripts/render_diagram.py workflows/001-test-model-tool.md
python3 -B -m unittest discover -s scripts
```

Potrzebne: macOS z Google Chrome i dostęp do sieci (Mermaid 12.0.0 z jsDelivr, z kontrolą sumy).

Po wygenerowaniu obejrzyj PNG (narzędziem Read) i sprawdź: brak pasków przewijania i nachodzących napisów, ikony w kwadratach, treść zgodna z workflow i kodem w pliku.

## Diagram komponentów

Skrypt obsługuje tylko diagram sekwencji. Przy pierwszym diagramie komponentów (etap 1) te same zasady (ikony, polskie opisy, źródło obok PNG) trzeba przenieść na niego i dopisać tutaj.
