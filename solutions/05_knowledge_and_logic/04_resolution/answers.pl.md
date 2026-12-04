[English](answers.md) | **Polski**

# Lekcja 5.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/05_knowledge_and_logic/04_resolution/README.pl.md).

## Część A

### Ćwiczenie 1: postać koniunkcyjna

```python
CNF = [{"P", "R"}, {"~Q", "R"}, {"~P", "Q", "~R"}]
```

<!-- generated:cnf-steps example=cnf_exercise lang=pl -->
Formuła: (P ⇒ Q) ⇔ R.

| Krok | Formuła po kroku |
|---|---|
| 1. usuń ⇔ | ((P ⇒ Q) ⇒ R) ∧ (R ⇒ (P ⇒ Q)) |
| 2. usuń ⇒ | (¬(¬P ∨ Q) ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |
| 3. przesuń ¬ do symboli | ((P ∧ ¬Q) ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |
| 4. rozdziel ∨ względem ∧ | (P ∨ R) ∧ (¬Q ∨ R) ∧ (¬R ∨ ¬P ∨ Q) |

Klauzule (kolejność literałów w klauzuli nie ma znaczenia):

1. P ∨ R
2. ¬Q ∨ R
3. ¬P ∨ Q ∨ ¬R
<!-- /generated -->

Najważniejszy jest krok 4: (*P* ∧ ¬*Q*) ∨ *R* rozdziela się na (*P* ∨ *R*) ∧ (¬*Q* ∨ *R*). Testy przyjmą też inną równoważną postać, np. z dodatkowymi klauzulami, które wynikają z tych trzech.

### Ćwiczenie 2: dowód przez sprzeczność

```python
PROOF = [
    (4, 13, {"~D12", "W11", "W22"}),
    (3, 14, {"W11", "W22"}),
    (2, 15, {"W11"}),
    (1, 16, set()),
]
```

<!-- generated:resolution-trace example=resolution_exercise lang=pl -->
Baza wiedzy KB: ¬W11; ¬W22; D12; D12 ⇔ (W11 ∨ W13 ∨ W22); ¬D21; D21 ⇔ (W11 ∨ W22 ∨ W31). Pytanie: W13.

Klauzule KB ∧ ¬W13 w postaci CNF:

1. ¬W11
2. ¬W22
3. D12
4. ¬D12 ∨ W11 ∨ W13 ∨ W22
5. D12 ∨ ¬W11
6. D12 ∨ ¬W13
7. D12 ∨ ¬W22
8. ¬D21
9. ¬D21 ∨ W11 ∨ W22 ∨ W31
10. D21 ∨ ¬W11
11. D21 ∨ ¬W22
12. D21 ∨ ¬W31
13. ¬W13 (z zaprzeczenia pytania)

| Klauzula | Rezolwenta klauzul | Rezolwenta |
|---|---|---|
| 14 | 4 i 13 | ¬D12 ∨ W11 ∨ W22 |
| 15 | 3 i 14 | W11 ∨ W22 |
| 16 | 2 i 15 | W11 |
| 17 | 1 i 16 | □ |

Klauzula pusta □ to sprzeczność, więc KB ⊨ W13.
<!-- /generated -->

To ten sam dowód co w sekcji „Intuicja” lekcji, tylko z zaprzeczeniem pytania: zakładamy ¬W13 i dochodzimy do sprzeczności. Równie dobra jest kolejność, która zaczyna od klauzul 3 i 4 (W11 ∨ W13 ∨ W22), a potem usuwa W11, W22 i W13. Klauzule 5–12 nie są potrzebne: rezolucja nie musi korzystać z całej bazy.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji: `resolve` przechodzi po literałach pierwszej klauzuli i pomija tautologie, a `pl_resolution` stosuje rezolucję do wszystkich par klauzul runda po rundzie i kończy, gdy w rundzie nie pojawi się nic nowego.

Alternatywy:

- [resolve_keeps_tautologies.py](alternatives/resolve_keeps_tautologies.py) zostawia rezolwenty z parą *A* i ¬*A*. Jest poprawna, ale wolniejsza: w małej hali robota jedno pytanie wymaga kilka razy więcej pracy;
- [given_clause_loop.py](alternatives/given_clause_loop.py) bierze klauzule po kolei z kolejki i stosuje rezolucję do każdej z nich tylko z klauzulami wziętymi wcześniej, więc żadnej pary nie sprawdza dwa razy.

## Pytania kontrolne

### 1. Dowód nie wprost

Rezolucja jest poprawna, ale nie wyprowadza każdego wniosku wprost: z *A* nie otrzyma *A* ∨ *B*, choć to wynika. Jest za to zupełna refutacyjnie: z każdego sprzecznego zbioru klauzul wyprowadzi □. KB ⊨ *α* dokładnie wtedy, gdy KB ∧ ¬*α* jest sprzeczne, więc szukając □ w klauzulach KB ∧ ¬*α*, rezolucja rozstrzyga każde pytanie o wynikanie.

Dobra odpowiedź zawiera:

- związek KB ⊨ *α* ⇔ KB ∧ ¬*α* sprzeczne;
- informację, że rezolucja nie jest zupełna przy wyprowadzaniu wprost, ale jest zupełna refutacyjnie.

### 2. Tani dowód, droga niewiedza

Gdy wniosek wynika, rezolucja kończy pracę przy pierwszej klauzuli pustej. Dowód bezpieczeństwa jest krótki, bo suche pole obok daje go w dwóch krokach, więc □ pojawia się już w drugiej rundzie. Gdy wniosek nie wynika, □ nie pojawi się nigdy, a rezolucja może to stwierdzić dopiero po wytworzeniu wszystkich klauzul, jakie się da. Z każdym odwiedzonym polem w bazie przybywa symboli i klauzul, a liczba możliwych rezolwent rośnie wykładniczo: 145, 302, 1197, 2535 i ponad 3000 klauzul po kolejnych ruchach.

Dobra odpowiedź zawiera:

- zatrzymanie przy pierwszej □ a konieczność nasycenia przy odpowiedzi „nie”;
- wzrost liczby klauzul z liczbą symboli.

### 3. Wnioskowanie w przód jako rezolucja

Reguła *a* ∧ *b* ⇒ *c* to klauzula Horna ¬*a* ∨ ¬*b* ∨ *c*, a fakt *a* to klauzula jednostkowa. Rezolucja faktu z regułą usuwa jedną przesłankę: ¬*b* ∨ *c*. Gdy usunie wszystkie, zostaje fakt *c*. Licznik przesłanek z lekcji 5.2 to właśnie liczba zaprzeczonych literałów (przesłanek), które jeszcze zostały w takiej klauzuli. Wnioskowanie w przód stosuje rezolucję tylko do faktów (klauzul jednostkowych) i reguł, a każdy fakt odpala każdą regułę najwyżej raz. Dlatego jego praca jest proporcjonalna do rozmiaru bazy. Ogólna rezolucja łączy dowolne pary klauzul i może tworzyć coraz dłuższe klauzule, a tych jest wykładniczo wiele.

Dobra odpowiedź zawiera:

- regułę jako klauzulę Horna i modus ponens jako rezolucję z faktem;
- ograniczenie do rezolucji z faktami jako powód liniowego czasu.

### 4. DPLL czy WalkSAT

DPLL. Pole jest bezpieczne, gdy KB ∧ W(pole) nie ma modelu, a DPLL jest zupełne: albo znajdzie model, albo przejrzy całą przestrzeń i stwierdzi, że go nie ma. WalkSAT może tylko znaleźć model. Gdy go nie znajdzie, nie wiadomo, czy modelu nie ma, czy szukał za krótko. Dla robota byłoby to groźne: „nie znalazłem modelu z wodą” nie dowodzi, że wody nie ma.

Dobra odpowiedź zawiera:

- sprowadzenie pytania o bezpieczeństwo do niespełnialności;
- zupełność DPLL i niezupełność WalkSAT.

### 5. Trudny środek

Przy małym *m*/*n* ograniczeń jest mało i modeli dużo, więc DPLL szybko trafia na któryś. Przy dużym *m*/*n* ograniczeń jest tak dużo, że klauzule jednostkowe i wczesne zakończenie odcinają gałęzie już po kilku przypisaniach i sprzeczność wychodzi szybko. Blisko 4,26 klauzuli na symbol mniej więcej połowa formuł jest spełnialna: modeli jest mało, a sprzeczność ujawnia się dopiero głęboko w drzewie, więc DPLL musi przejrzeć wiele gałęzi. W eksperymencie 4 mediana wywołań DPLL rosła od 18 przy *m*/*n* = 2 do 136 przy 4,5 i spadała do 44 przy 7.

Dobra odpowiedź zawiera:

- wyjaśnienie obu łatwych krańców;
- związek trudności z tym, że około połowa formuł jest spełnialna;
- odwołanie do pomiaru.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Eksperyment 1: przykład / ćwiczenie / wniosek, który nie wynika | 9 klauzul w 2 rundach / 165 w 4 / 18 w 4 |
| Eksperyment 2: robot z rezolucją, najwyżej 14 symboli | 6 pól, potem pytanie byłoby za duże; najdłuższe pytanie 1,4 s |
| Eksperyment 2: pierwsze nierozstrzygnięte pytanie po 3, 4, 5, 6 polach | 145, 302, 1197, 2535 klauzul; od 7 pól ponad 3000 |
| Eksperyment 2: dowód bezpieczeństwa następnego pola | od 10 do 125 klauzul, zawsze 2 rundy |
| Eksperyment 3: najwolniejsze pytanie | sprawdzanie modeli 0,14 s (17 symboli), rezolucja 1,5 s (14 symboli), DPLL 0,0004 s |
| Eksperyment 3: DPLL w hali 5 × 5 | 12 z 21 suchych pól, woda na (2, 5) i (3, 3), pytania do 29 symboli, ok. 0,01 s |
| Eksperyment 4: spełnialne formuły (40 symboli, po 20) | 20/20 do *m*/*n* = 3,5; 16/20 przy 4 i 4,25; 8/20 przy 4,5; 2/20 przy 5; 0/20 przy 6 i 7 |
| Eksperyment 4: mediana wywołań DPLL | 18, 20, 38, 80, 80, 136, 100, 65, 44 dla *m*/*n* = 2, 3, 3,5, 4, 4,25, 4,5, 5, 6, 7 |
| Eksperyment 4: WalkSAT | znalazł model każdej spełnialnej formuły; mediana zmian 10, 30, 94, 86, 170, 296, 486 dla *m*/*n* = 2, 3, 3,5, 4, 4,25, 4,5, 5 |
