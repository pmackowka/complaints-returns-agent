# Diagram sekwencji UML: zgłoszenie zwrotu → decyzja → przelew

Przykład: klient oddaje czapkę z zamówienia ZAM-1002, dane syntetyczne. To planowany przebieg, agent jeszcze nie powstał. Proces biznesowy: [BPMN to-be](diagrams/returns/to-be.svg).

```mermaid
sequenceDiagram
    autonumber
    actor K as Klient
    participant C as :Czat
    participant R as :Router
    participant L as :ClaudeHaiku
    participant A as :AgentZwrotów
    participant API as :APIZamówień
    participant B as :BazaWiedzy
    participant RG as :RegułyZwrotu
    participant Z as :RejestrZdarzeń
    actor O as ObsługaZwrotów
    actor KO as Koordynator
    actor M as Magazyn
    actor F as Finanse

    Note over K,F: Etap 1: zgłoszenie i router
    Note over Z: zapisuje zdarzenie z każdego kroku

    K->>C: klient → czat: „Chcę oddać czapkę z zamówienia ZAM-1002”
    C->>R: czat → router: treść zgłoszenia
    R->>L: router → claude haiku: zgłoszenie, instrukcja routera
    L--)R: claude haiku → router: zwrot / inne / niejasne
    break inne lub niejasne
        R->>O: router → obsługa zwrotów: zgłoszenie z kontekstem
    end
    R->>A: router → agent zwrotów: zwrot e-commerce

    Note over K,F: Etap 2: zamówienie i produkty

    opt brak numeru zamówienia
        A--)K: agent zwrotów → klient: prośba o numer lub e-mail
        K->>A: klient → agent zwrotów: numer zamówienia
    end
    Note over K,A: brak odpowiedzi przez 7 dni (propozycja) zamyka sprawę
    A->>API: agent zwrotów → api zamówień: GET zamówienie ZAM-1002
    break brak zamówienia albo błąd API
        API--)A: api zamówień → agent zwrotów: 404 albo 500
        A->>O: agent zwrotów → obsługa zwrotów: zgłoszenie z kontekstem
    end
    API--)A: api zamówień → agent zwrotów: pozycje, rodzaje produktów, ceny, data dostawy
    loop do potwierdzenia listy produktów przez klienta
        A->>L: agent zwrotów → claude haiku: wiadomości klienta i pozycje zamówienia
        L--)A: claude haiku → agent zwrotów: które produkty wracają
        A--)K: agent zwrotów → klient: lista produktów do potwierdzenia
        opt od 15. do 30. dnia od dostawy
            A--)K: agent zwrotów → klient: czy towar jest nieużywany i ma metki?
        end
        opt produkt higieniczny w zapieczętowanym opakowaniu (sealed_hygiene)
            A--)K: agent zwrotów → klient: czy opakowanie pozostało zamknięte po dostawie?
        end
        break brak odpowiedzi przez 7 dni (propozycja)
            A->>Z: agent zwrotów → rejestr zdarzeń: Zamknięte: brak potwierdzenia
        end
        alt klient potwierdza listę
            K->>A: klient → agent zwrotów: potwierdzenie listy i wymagane deklaracje
        else klient odrzuca listę lub odpowiada bez potwierdzenia
            K->>A: klient → agent zwrotów: odpowiedź bez potwierdzenia listy
            Note over A,L: Agent ponownie rozpoznaje produkty i pyta o potwierdzenie
        end
    end

    Note over K,F: Etap 3: reguły i decyzja

    A->>RG: agent zwrotów → reguły zwrotu: potwierdzone produkty i deklaracje klienta
    RG->>API: reguły zwrotu → api zamówień: GET zamówienie ZAM-1002
    API--)RG: api zamówień → reguły zwrotu: ceny po rabatach, rodzaje produktów, data dostawy, zwroty z pola returns
    RG->>Z: reguły zwrotu → rejestr zdarzeń: odczytaj wcześniejsze zgody dla tego zamówienia
    Z--)RG: rejestr zdarzeń → reguły zwrotu: produkty z wcześniej zatwierdzonych zgłoszeń
    Note over RG: Z rejestru dolicz tylko zgłoszenia bez przyjętej paczki, których jeszcze nie ma w returns
    RG--)A: reguły zwrotu → agent zwrotów: suma wartości produktów z bieżącego zgłoszenia, returns i wcześniejszych zgód spoza API, bez dostawy
    A->>B: agent zwrotów → baza wiedzy: pytanie o regułę zwrotu
    B--)A: baza wiedzy → agent zwrotów: fragment regulaminu z cytatem
    break brak źródła
        A->>O: agent zwrotów → obsługa zwrotów: zgłoszenie z kontekstem
    end
    A->>RG: agent zwrotów → reguły zwrotu: sprawdź termin, deklaracje, wyłączenia i próg 100 zł
    Note over RG: sealed_hygiene wyklucza zwrot dopiero po otwarciu opakowania po dostawie, custom_made zawsze
    alt do 100 zł włącznie, w terminie, komplet danych, wymagane warunki potwierdzone, bez wyłączeń
        RG->>Z: reguły zwrotu → rejestr zdarzeń: zatwierdzone regułą
        RG--)A: reguły zwrotu → agent zwrotów: zgoda
    else powyżej 100 zł, po terminie, towar wyłączony lub brak potwierdzenia wymaganych warunków
        RG--)A: reguły zwrotu → agent zwrotów: potrzebna decyzja człowieka
        A->>O: agent zwrotów → obsługa zwrotów: sprawa z cytatem
        alt decyzja obsługi
            O--)A: obsługa zwrotów → agent zwrotów: przyjąć albo odmówić (do 14 dni tylko przy wyłączeniu)
        else wyjątek po terminie
            O->>KO: obsługa zwrotów → koordynator: prośba o wyjątek
            KO--)A: koordynator → agent zwrotów: zgoda albo odmowa
        end
    end
    break odmowa
        A--)K: agent zwrotów → klient: odmowa z uzasadnieniem
    end
    A--)K: agent zwrotów → klient: instrukcja z kartką zwrotu

    Note over K,F: Etap 4: magazyn i wypłata

    K->>M: klient → magazyn: paczka
    break brak numeru w paczce
        M->>O: magazyn → obsługa zwrotów: paczka do wyjaśnienia
    end
    Note over A,F: wypłata najpóźniej 14 dni od zgłoszenia, oględziny jej nie przesuwają
    M->>M: magazyn → magazyn: zapis „przyjęte”, weryfikacja deklaracji podczas oględzin i zapis wyniku „sprawdzone”
    A->>API: agent zwrotów → api zamówień: GET status paczki
    API--)A: api zamówień → agent zwrotów: przyjęte, wynik oględzin
    alt wszystko zgodne
        alt zatwierdzony regułą
            A->>F: agent zwrotów → finanse: wniosek o wypłatę
        else zatwierdzony przez człowieka
            A->>KO: agent zwrotów → koordynator: wniosek o wypłatę
            KO->>F: koordynator → finanse: zatwierdzona wypłata
        end
        F--)K: finanse → klient: przelew
    else niezgodność
        A->>KO: agent zwrotów → koordynator: niezgodność do wyjaśnienia
        opt brak decyzji w terminie
            A-)KO: agent zwrotów → koordynator: e-mail z przypomnieniem
        end
        alt wypłacić
            KO->>F: koordynator → finanse: zatwierdzona wypłata
            F--)K: finanse → klient: przelew
        else nie wypłacać
            KO--)K: koordynator → klient: odmowa wypłaty
        end
    end
```
