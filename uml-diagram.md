# Diagram sekwencji UML: zgłoszenie zwrotu → decyzja → przelew

Przykład: klient oddaje czapkę z zamówienia ZAM-1002, dane syntetyczne. To planowany przebieg, agent jeszcze nie powstał. Proces biznesowy: [BPMN to-be](diagrams/returns/to-be.svg).

```mermaid
sequenceDiagram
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

    K->>C: „Chcę oddać czapkę z zamówienia ZAM-1002”
    C->>R: treść zgłoszenia
    R->>L: zgłoszenie, instrukcja routera
    L--)R: zwrot / inne / niejasne
    break inne lub niejasne
        R->>O: zgłoszenie z kontekstem
    end
    R->>A: zwrot e-commerce

    Note over K,F: Etap 2: zamówienie i produkty

    opt brak numeru zamówienia
        A--)K: prośba o numer lub e-mail
        K->>A: numer zamówienia
    end
    Note over K,A: brak odpowiedzi przez 7 dni (propozycja) zamyka sprawę
    A->>API: GET zamówienie ZAM-1002
    break brak zamówienia albo błąd API
        API--)A: 404 albo 500
        A->>O: zgłoszenie z kontekstem
    end
    API--)A: pozycje, ceny, data dostawy
    A->>L: wiadomość klienta, pozycje zamówienia
    L--)A: które produkty wracają
    A--)K: lista produktów do potwierdzenia
    K->>A: tak albo nie
    break klient zaprzecza
        A->>O: zgłoszenie z kontekstem
    end

    Note over K,F: Etap 3: reguły i decyzja

    A->>RG: potwierdzone produkty
    RG->>API: GET ceny i data dostawy
    API--)RG: ceny, data dostawy
    RG--)A: suma zwrotów z zamówienia
    A->>B: pytanie o regułę zwrotu
    B--)A: fragment regulaminu z cytatem
    break brak źródła
        A->>O: zgłoszenie z kontekstem
    end
    A->>RG: sprawdź termin i próg 100 zł
    alt do 100 zł włącznie, w terminie, komplet danych, bez wyłączeń
        RG->>Z: zatwierdzone regułą
        RG--)A: zgoda
    else powyżej 100 zł, po terminie albo towar wyłączony
        RG--)A: potrzebna decyzja człowieka
        A->>O: sprawa z cytatem
        alt decyzja obsługi
            O--)A: przyjąć albo odmówić (do 14 dni tylko przy wyłączeniu)
        else wyjątek po terminie
            O->>KO: prośba o wyjątek
            KO--)A: zgoda albo odmowa
        end
    end
    break odmowa
        A--)K: odmowa z uzasadnieniem
    end
    A--)K: instrukcja z kartką zwrotu

    Note over K,F: Etap 4: magazyn i wypłata

    K->>M: paczka
    break brak numeru w paczce
        M->>O: paczka do wyjaśnienia
    end
    Note over A,F: wypłata najpóźniej 14 dni od zgłoszenia, oględziny jej nie przesuwają
    M->>M: zapis „przyjęte” i „sprawdzone” w systemie sklepu
    A->>API: GET status paczki
    API--)A: przyjęte, wynik oględzin
    alt wszystko zgodne
        alt zatwierdzony regułą
            A->>F: wniosek o wypłatę
        else zatwierdzony przez człowieka
            A->>KO: wniosek o wypłatę
            KO->>F: zatwierdzona wypłata
        end
        F--)K: przelew
    else niezgodność
        A->>KO: niezgodność do wyjaśnienia
        opt brak decyzji w terminie
            A-)KO: e-mail z przypomnieniem
        end
        alt wypłacić
            KO->>F: zatwierdzona wypłata
            F--)K: przelew
        else nie wypłacać
            KO--)K: odmowa wypłaty
        end
    end
```
