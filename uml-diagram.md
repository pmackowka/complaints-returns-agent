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
    API--)A: api zamówień → agent zwrotów: pozycje, ceny, data dostawy
    A->>L: agent zwrotów → claude haiku: wiadomość klienta, pozycje zamówienia
    L--)A: claude haiku → agent zwrotów: które produkty wracają
    A--)K: agent zwrotów → klient: lista produktów do potwierdzenia
    K->>A: klient → agent zwrotów: tak albo nie
    break klient zaprzecza
        A->>O: agent zwrotów → obsługa zwrotów: zgłoszenie z kontekstem
    end

    Note over K,F: Etap 3: reguły i decyzja

    A->>RG: agent zwrotów → reguły zwrotu: potwierdzone produkty
    RG->>API: reguły zwrotu → api zamówień: GET ceny i data dostawy
    API--)RG: api zamówień → reguły zwrotu: ceny, data dostawy
    RG--)A: reguły zwrotu → agent zwrotów: suma zwrotów z zamówienia
    A->>B: agent zwrotów → baza wiedzy: pytanie o regułę zwrotu
    B--)A: baza wiedzy → agent zwrotów: fragment regulaminu z cytatem
    break brak źródła
        A->>O: agent zwrotów → obsługa zwrotów: zgłoszenie z kontekstem
    end
    A->>RG: agent zwrotów → reguły zwrotu: sprawdź termin i próg 100 zł
    alt do 100 zł włącznie, w terminie, komplet danych, bez wyłączeń
        RG->>Z: reguły zwrotu → rejestr zdarzeń: zatwierdzone regułą
        RG--)A: reguły zwrotu → agent zwrotów: zgoda
    else powyżej 100 zł, po terminie albo towar wyłączony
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
    M->>M: magazyn: zapis „przyjęte” i „sprawdzone” w systemie sklepu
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
