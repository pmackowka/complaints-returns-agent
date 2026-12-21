# Diagram stanów UML: sprawa zwrotu od zgłoszenia do wypłaty

Przykład: ta sama sprawa co w [diagramie sekwencji](uml-diagram-sekwencji.md), czyli klient oddaje czapkę z zamówienia ZAM-1002, dane syntetyczne. Diagram pokazuje, w jakich stanach może być sprawa i które przejścia są dozwolone, a nie kto kogo wywołuje. „Paczka przyjęta” i „Niezgodność po oględzinach” odpowiadają statusom z API zamówień (`received`, `inspected_issue`), a zgodne oględziny (`inspected_ok`) to przejście do „Czeka na wypłatę”. To planowany przebieg, agent jeszcze nie powstał. Proces biznesowy: [BPMN to-be](diagrams/returns/to-be.svg).

```mermaid
stateDiagram-v2
    state "Zgłoszone" as Zgloszone
    state "Czeka na klienta" as CzekaNaKlienta
    state "Sprawdzane regułami" as Sprawdzane
    state "Czeka na decyzję obsługi" as CzekaNaObsluge
    state "Czeka na koordynatora" as CzekaNaKoordynatora
    state "Zatwierdzone regułą" as ZatwierdzoneRegula
    state "Zatwierdzone przez człowieka" as ZatwierdzoneCzlowiek
    state "Paczka przyjęta" as PaczkaPrzyjeta
    state "Niezgodność po oględzinach" as Niezgodnosc
    state "Czeka na wypłatę" as CzekaNaWyplate
    state "Wypłacone" as Wyplacone
    state "Odrzucone" as Odrzucone
    state "Odmowa wypłaty" as OdmowaWyplaty
    state "Zamknięte: brak odpowiedzi" as BrakOdpowiedzi
    state "Zamknięte: brak potwierdzenia" as BrakPotwierdzenia

    [*] --> Zgloszone: klient zgłasza zwrot
    Zgloszone --> CzekaNaObsluge: router: inne lub niejasne
    Zgloszone --> CzekaNaKlienta: router: zwrot / prośba o numer i potwierdzenie produktów
    CzekaNaKlienta --> Sprawdzane: klient potwierdził produkty
    CzekaNaKlienta --> CzekaNaKlienta: odpowiedź bez potwierdzenia listy / ponowne rozpoznanie produktów i pytanie o potwierdzenie
    CzekaNaKlienta --> CzekaNaObsluge: API 404 lub 500
    CzekaNaKlienta --> BrakOdpowiedzi: brak odpowiedzi na pytanie o numer przez 7 dni (propozycja)
    CzekaNaKlienta --> BrakPotwierdzenia: brak odpowiedzi na listę produktów przez 7 dni (propozycja)
    Sprawdzane --> ZatwierdzoneRegula: do 100 zł, w terminie, komplet danych, bez wyłączeń
    Sprawdzane --> CzekaNaObsluge: powyżej 100 zł, po terminie, wyłączenie albo brak źródła
    CzekaNaObsluge --> ZatwierdzoneCzlowiek: obsługa przyjmuje zwrot
    CzekaNaObsluge --> Odrzucone: obsługa odmawia (do 14 dni tylko przy wyłączeniu)
    CzekaNaObsluge --> CzekaNaKoordynatora: wyjątek po terminie
    CzekaNaKoordynatora --> ZatwierdzoneCzlowiek: zgoda
    CzekaNaKoordynatora --> Odrzucone: odmowa
    ZatwierdzoneRegula --> PaczkaPrzyjeta: magazyn przyjmuje paczkę
    ZatwierdzoneCzlowiek --> PaczkaPrzyjeta: magazyn przyjmuje paczkę
    ZatwierdzoneRegula --> CzekaNaObsluge: paczka bez numeru
    ZatwierdzoneCzlowiek --> CzekaNaObsluge: paczka bez numeru
    PaczkaPrzyjeta --> CzekaNaWyplate: oględziny zgodne / wniosek o wypłatę
    PaczkaPrzyjeta --> Niezgodnosc: oględziny wykazały niezgodność
    Niezgodnosc --> Niezgodnosc: brak decyzji w terminie / e-mail z przypomnieniem
    Niezgodnosc --> CzekaNaWyplate: koordynator każe wypłacić
    Niezgodnosc --> OdmowaWyplaty: koordynator odmawia wypłaty
    CzekaNaWyplate --> Wyplacone: Finanse wykonują przelew
    Wyplacone --> [*]
    Odrzucone --> [*]
    OdmowaWyplaty --> [*]
    BrakOdpowiedzi --> [*]
    BrakPotwierdzenia --> [*]

    note right of CzekaNaWyplate
        wypłata najpóźniej 14 dni od zgłoszenia
    end note
```

Agent sam przechodzi tylko do „Czeka na klienta”, „Sprawdzane regułami” i „Zatwierdzone regułą”. „Zatwierdzone przez człowieka”, „Odrzucone”, „Odmowa wypłaty” i „Wypłacone” zawsze zapisuje człowiek, a próba zmiany stanu w inny sposób ma zostać odrzucona.
