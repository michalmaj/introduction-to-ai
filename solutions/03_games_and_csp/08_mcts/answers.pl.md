[English](answers.md) | **Polski**

# Lekcja 3.8 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/03_games_and_csp/08_mcts/README.pl.md).

## Część A

Odpowiedź:

```python
UCB_AT_ROOT = {"B": 1.58, "C": 1.45, "D": 1.69}
SELECTED_PATH = ["A", "D", "I"]
STATS_AFTER = {
    "B": (6, 8),
    "C": (2, 5),
    "D": (2, 4),
    "I": (1, 2),
    "J": (0, 1),
    "S": (1, 1),
}
```

**UCB1 w korzeniu.** N(A) = 16, więc ln 16 ≈ 2,773:

- UCB1(B) = 6/8 + √2 · √(2,773 / 8) ≈ 0,750 + 0,833 = 1,583;
- UCB1(C) = 2/5 + √2 · √(2,773 / 5) ≈ 0,400 + 1,053 = 1,453;
- UCB1(D) = 1/3 + √2 · √(2,773 / 3) ≈ 0,333 + 1,360 = 1,693.

B ma najlepszą średnią, ale D był odwiedzany najrzadziej i dostaje największą premię za eksplorację, więc wybór idzie do D.

**Dalej w D.** N(D) = 3, a ln 3 ≈ 1,099. UCB1(I) = 1/1 + √2 · √(1,099 / 1) ≈ 1 + 1,482 = 2,482, a UCB1(J) = 0/1 + 1,482 = 1,482. Wybór idzie do I. Węzeł I ma niewypróbowane ruchy S i T, więc wybór kończy się w I:

<!-- generated:mcts-tree example=mcts_exercise show=ucb lang=pl -->
```mermaid
graph TD
    A["▲ A 16"] -->|1,58| B["▼ B 6/8"]
    A -->|1,45| C["▼ C 2/5"]
    A ==>|1,69| D["▼ D 1/3"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D ==>|2,48| I["▲ I 1/1"]
    D -->|1,48| J["▲ J 0/1"]
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,S,T,U,V untried
```
<!-- /generated -->

**Reszta iteracji.** Rozwinięcie dodaje S, pierwszy niewypróbowany ruch I. S jest stanem końcowym z wygraną MAX, więc symulacja kończy się od razu. Propagacja wstecz:

- S: ruch do S wybierał gracz z I, czyli MAX, który wygrał, więc S ma 1/1;
- I: ruch do I wybierał gracz z D, czyli MIN, który przegrał, więc I dostaje 0 i ma 1/2;
- D: ruch do D wybierał MAX, więc D dostaje 1 i ma 2/4;
- A ma 17 odwiedzin, a B, C i J się nie zmieniają.

<!-- generated:mcts-tree example=mcts_exercise show=after lang=pl -->
```mermaid
graph TD
    A["▲ A 17"] --> B["▼ B 6/8"]
    A --> C["▼ C 2/5"]
    A --> D["▼ D 2/4"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D --> I["▲ I 1/2"]
    D --> J["▲ J 0/1"]
    I --> S(["S 1/1"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,T,U,V untried
    classDef changed stroke-width:3px,font-weight:bold
    class A,D,I,S changed
```
<!-- /generated -->

Najczęstsza pomyłka to dodanie 1 także do I. To dokładnie błąd „każda nagroda dla gracza z korzenia”: statystyki I należą do MIN.

## Część B

Rozwiązanie wzorcowe to sześć krótkich funkcji, które odpowiadają pseudokodowi z lekcji. `mcts_search` tworzy `random.Random(seed)` raz i przekazuje go do `simulate`. Rozwinięcie bierze pierwszy niewypróbowany ruch, a ostateczny ruch prowadzi do najczęściej odwiedzanego dziecka korzenia.

Alternatywy:

- [best_average_move.py](alternatives/best_average_move.py) wybiera na końcu dziecko korzenia o najlepszej średniej zamiast najczęściej odwiedzanego. Po wielu iteracjach oba wybory prawie zawsze się pokrywają, bo UCB1 najczęściej odwiedza najlepsze dziecko.
- [random_expansion.py](alternatives/random_expansion.py) rozwija losowy niewypróbowany ruch, wylosowany tym samym `rng`, więc przeszukiwanie da się powtórzyć.
- [children_first.py](alternatives/children_first.py) dodaje nowe dziecko na początek listy `children`. Kolejność dzieci nie ma znaczenia poza rozstrzyganiem remisów UCB1.
- [recursive_iteration.py](alternatives/recursive_iteration.py) zapisuje jedną iterację jako rekurencyjne zejście, które wraca ze stanem końcowym rozgrywki i po drodze aktualizuje statystyki.

## Pytania kontrolne

### 1. B i D

UCB1 to średnia plus premia za rzadkie odwiedziny. B ma najlepszą średnią (0,75), ale był odwiedzany 8 razy, więc jego premia jest mała (0,83). D ma średnią tylko 0,33, ale odwiedzano go 3 razy, więc premia jest duża (1,36). Suma dla D (1,69) przewyższa sumę dla B (1,58). Trzy rozgrywki to za mało, żeby uznać D za słaby ruch, więc przeszukiwanie sprawdza go jeszcze raz.

Dobra odpowiedź zawiera:

- dwa składniki UCB1 i liczby dla B i D;
- wyjaśnienie, że mało odwiedzin oznacza niepewną średnią;
- uwagę, że czysta eksploatacja wybrałaby B.

### 2. Statystyki dla gracza, który wykonał ruch do węzła

O tym, którym dzieckiem pójść, decyduje gracz, który ma ruch w rodzicu. Porównuje dzieci według swoich wyników, więc statystyki dziecka muszą być liczone dla niego. W węźle, w którym ruch ma MIN, statystyki dzieci są wynikami MIN. Gdyby wszystkie węzły liczyły wynik gracza z korzenia, MIN wybierałby ruchy najlepsze dla MAX, czyli przeszukiwanie zakładałoby, że przeciwnik pomaga. W testach z kółkiem i krzyżykiem taki błąd znajduje jedyny dobry ruch w 0 ziarnach na 10.

Dobra odpowiedź zawiera:

- kto wybiera między dziećmi i według czego;
- skutek liczenia wszystkiego z perspektywy korzenia: przeciwnik „pomaga”;
- przykład z ćwiczenia (I należy do MIN) albo z testów.

### 3. 10 000 iteracji z liniami ważonymi, 1 000 bez oceny

Rozgrywka losowa to bardzo słaba ocena pozycji: przypadkowe ruchy obu stron nie przypominają prawdziwej partii. MCTS nadrabia to liczbą iteracji, bo z czasem drzewo zastępuje losowe ruchy wybranymi. Alfa-beta bez oceny widzi tylko dwa półruchy i poza nimi nic nie wie, więc MCTS z 1 000 iteracji, które sięgają głębiej, ma nad nią przewagę (9–0–3, a przy 3 000 iteracji 11–1–0). Linie ważone zawierają prawdziwą wiedzę o grze: liczą groźby i wolne linie. Żeby ją dogonić, MCTS potrzebuje dużo więcej iteracji, a i przy 10 000 kończy się głównie remisami (2–7–3).

Dobra odpowiedź zawiera:

- uwagę, że losowa rozgrywka jest słabą oceną;
- porównanie wiedzy obu przeciwników;
- liczby z tabeli w lekcji albo z notebooka.

### 4. *c* = 0

Bez członu eksploracji UCB1 to sama średnia. Ruch, którego pierwsza rozgrywka zakończyła się porażką, ma średnią 0 i może już nigdy nie zostać wybrany, choć był dobry. W ćwiczeniu z *c* = 0 wybór poszedłby do B, a D nie dostałby szansy na poprawę. W notebooku przy pozycji `O.X / ... / .X.` i 300 iteracjach *c* = 0 znajduje jedyny dobry ruch w 10 ziarnach na 20, a *c* = √2 w 19.

Dobra odpowiedź zawiera:

- stwierdzenie, że zostaje sama eksploatacja;
- mechanizm błędu: pechowa pierwsza rozgrywka przekreśla ruch;
- przykład z ćwiczenia albo z notebooka.

### 5. MCTS z funkcją oceny

Są dwa główne sposoby. Pierwszy to krótsza rozgrywka: zamiast grać do końca, zatrzymać ją po kilku ruchach i ocenić pozycję funkcją oceny, zamienioną na liczbę od 0 do 1. Drugi to lepsza polityka rozgrywki: zamiast ruchów zupełnie losowych częściej wybierać ruchy, które funkcja oceny uważa za dobre. Można też ocenić nowy węzeł od razu przy rozwinięciu. AlphaGo robił oba: sieć wartości oceniała pozycje, a sieć polityki podpowiadała ruchy.

Dobra odpowiedź zawiera:

- co najmniej jeden z dwóch sposobów: ocenę zamiast rozgrywki do końca albo rozgrywkę prowadzoną oceną;
- uwagę, że ocenę trzeba przeliczyć na skalę nagród od 0 do 1.
