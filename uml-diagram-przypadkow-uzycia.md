# Diagram przypadków użycia UML: zwrot e-commerce

Kto czego chce od systemu obsługi zwrotów. Aktorzy (osoby w rolach) są poza granicą systemu, przypadki użycia w środku. Diagram nie pokazuje kolejności (to [diagram sekwencji](uml-diagram-sekwencji.md)) ani stanów sprawy (to [diagram stanów](uml-diagram-stanow.md)). Agent, router, reguły i testowe API należą do wnętrza systemu. To planowany zakres, agent jeszcze nie powstał. Proces biznesowy: [BPMN to-be](diagrams/returns/to-be.svg).

```mermaid
usecase-beta
direction LR
actor Klient
actor Obsluga("Obsługa zwrotów")
actor Koordynator
actor Magazyn
actor Finanse
systemBoundary zwroty["System obsługi zwrotów"]
  Zglosic("Zgłosić zwrot")
  Potwierdzic("Potwierdzić produkty do zwrotu")
  Sprawdzic("Sprawdzić zamówienie i regulamin")
  Zatwierdzic("Zatwierdzić zwrot do 100 zł regułą")
  Przekazac("Przekazać sprawę człowiekowi")
  Rozstrzygnac("Rozstrzygnąć zwrot powyżej progu lub z wyłączeniem")
  Wyjatek("Zatwierdzić wyjątek po terminie")
  Przyjac("Przyjąć paczkę i zapisać oględziny")
  Niezgodnosc("Rozstrzygnąć niezgodność po oględzinach")
  Wniosek("Zatwierdzić wypłatę zwrotu zatwierdzonego przez człowieka")
  Przelew("Wykonać przelew zwrotu")
end
Klient --> Zglosic
Klient --> Potwierdzic
Zglosic ..> : include Potwierdzic
Zglosic ..> : include Sprawdzic
Zatwierdzic ..> : extend Zglosic
Przekazac ..> : extend Zglosic
Obsluga --> Rozstrzygnac
Koordynator --> Wyjatek
Koordynator --> Niezgodnosc
Koordynator --> Wniosek
Magazyn --> Przyjac
Finanse --> Przelew
```

`«include»` oznacza krok, który zawsze jest częścią zgłoszenia. `«extend»` oznacza zachowanie warunkowe: reguła zatwierdza zwrot do 100 zł, w terminie i bez wyłączeń, w przeciwnym razie sprawa trafia do człowieka.
