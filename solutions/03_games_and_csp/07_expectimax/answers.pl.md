[English](answers.md) | **Polski**

# Lekcja 3.7 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/03_games_and_csp/07_expectimax/README.pl.md).

## Część A

Odpowiedź:

```python
EXPECTIMINIMAX_VALUES = {
    "A": 4.2,
    "B": 3.5,
    "C": 4.2,
    "D": 3.8,
    "E": 3,
    "F": 4,
    "G": 1,
    "H": 5,
    "I": 2,
    "J": 8,
}
BEST_MOVE = "C"
SQUARED_BEST_MOVE = "B"
```

**Drzewo 1.** Węzły MIN biorą mniejszy liść: E = min(3, 8) = 3, F = min(6, 4) = 4, G = min(9, 1) = 1, H = min(5, 7) = 5, I = min(2, 6) = 2, J = min(8, 9) = 8. Węzły losowe liczą wartość oczekiwaną:

- B = 0,5 · 3 + 0,5 · 4 = 3,5;
- C = 0,2 · 1 + 0,8 · 5 = 4,2;
- D = 0,7 · 2 + 0,3 · 8 = 3,8.

MAX wybiera C, a korzeń jest wart 4,2:

<!-- generated:game-tree example=expectimax_exercise values=expectiminimax lang=pl -->
```mermaid
graph TD
    A["▲ A = 4,2"] --> B(("B = 3,5"))
    A ==> C(("C = 4,2"))
    A --> D(("D = 3,8"))
    B -->|0,5| E["▼ E = 3"]
    B -->|0,5| F["▼ F = 4"]
    C -->|0,2| G["▼ G = 1"]
    C -->|0,8| H["▼ H = 5"]
    D -->|0,7| I["▼ I = 2"]
    D -->|0,3| J["▼ J = 8"]
    E --> E1(["E1: 3"])
    E --> E2(["E2: 8"])
    F --> F1(["F1: 6"])
    F --> F2(["F2: 4"])
    G --> G1(["G1: 9"])
    G ==> G2(["G2: 1"])
    H ==> H1(["H1: 5"])
    H --> H2(["H2: 7"])
    I --> I1(["I1: 2"])
    I --> I2(["I2: 6"])
    J --> J1(["J1: 8"])
    J --> J2(["J2: 9"])
```
<!-- /generated -->

Drzewo jest tak dobrane, że każdy z typowych błędów daje inny ruch. Kto potraktuje los jak przeciwnika, dostanie B = 3, C = 1 i D = 2, więc wybierze B. Kto policzy zwykłą średnią, dostanie B = 3,5, C = 3 i D = 5, więc wybierze D.

**Drzewo 2.** Bez zmian B = 0,5 · 2 + 0,5 · 8 = 5, a C = 0,5 · 5 + 0,5 · 6 = 5,5, więc MAX wybiera C:

<!-- generated:game-tree example=scale_exercise values=expectiminimax lang=pl -->
```mermaid
graph TD
    A["▲ A = 5,5"] --> B(("B = 5"))
    A ==> C(("C = 5,5"))
    B -->|0,5| B1(["B1: 2"])
    B -->|0,5| B2(["B2: 8"])
    C -->|0,5| C1(["C1: 5"])
    C -->|0,5| C2(["C2: 6"])
```
<!-- /generated -->

Po podniesieniu liści do kwadratu B = 0,5 · 4 + 0,5 · 64 = 34, a C = 0,5 · 25 + 0,5 · 36 = 30,5, więc MAX wybiera B:

<!-- generated:game-tree example=scale_exercise values=expectiminimax transform=square lang=pl -->
```mermaid
graph TD
    A["▲ A = 34"] ==> B(("B = 34"))
    A --> C(("C = 30,5"))
    B -->|0,5| B1(["B1: 4"])
    B -->|0,5| B2(["B2: 64"])
    C -->|0,5| C1(["C1: 25"])
    C -->|0,5| C2(["C2: 36"])
```
<!-- /generated -->

Gdyby w miejscu węzłów losowych stały węzły MIN, wybór by się nie zmienił: przed zmianą B = 2 i C = 5, po niej B = 4 i C = 25, czyli w obu przypadkach C.

## Część B

Rozwiązanie wzorcowe to minimaks z lekcji 3.1 z czwartym przypadkiem dla węzła losowego i ze słownikiem `solved`, tworzonym na początku każdego wywołania. Każdy stan jest liczony raz: przy całej grze z poślizgiem to 21 645 stanów i 81 918 wywołań `result`.

Alternatywy:

- [three_functions.py](alternatives/three_functions.py) ma trzy funkcje, jak w podręczniku: dla węzłów MAX, MIN i losowych. Funkcja wybierająca, którą z nich wywołać, korzysta z jednej tablicy transpozycji.
- [chance_before_terminal.py](alternatives/chance_before_terminal.py) sprawdza przypadek `CHANCE` przed testem końca gry. Kolejność nie ma znaczenia, bo węzeł losowy nigdy nie jest stanem końcowym.
- [functools_cache.py](alternatives/functools_cache.py) zamiast własnego słownika używa `functools.cache` na funkcji wewnętrznej. Funkcja wewnętrzna powstaje przy każdym wywołaniu, więc i jej pamięć jest nowa.

## Pytania kontrolne

### 1. Dlaczego środek

W zwykłym kółku i krzyżyku każde otwarcie prowadzi przy dobrej grze do remisu, więc minimaks widzi dziewięć ruchów wartych 0. Z poślizgiem gra przestaje być wymuszonym remisem. Przeciwnik może nie zablokować groźby, bo jego znak się ześlizgnie, a mój znak może się ześlizgnąć na pole, które i tak jest przydatne. Środek leży na czterech liniach, róg na trzech, a pole przy krawędzi na dwóch. Krzyżyk w środku daje więc najwięcej okazji, żeby skorzystać z cudzych poślizgów. Przy *p* = 0,2 środek jest wart 0,3347, róg 0,1654, a pole przy krawędzi 0,0974.

Dobra odpowiedź zawiera:

- powód, dla którego minimaks nie odróżnia otwarć: przy dobrej grze wszystkie kończą się remisem;
- rolę poślizgu: nieudane bloki i groźby przeciwnika, które się nie spełniają;
- liczbę linii przechodzących przez środek, róg i pole przy krawędzi.

### 2. Kwadraty liści

Minimaks porównuje wartości tylko ze sobą. Podniesienie dodatnich liczb do kwadratu nie zmienia ich kolejności, więc minimaks wybierze to samo. Expectimax liczy średnie ważone, a w średniej ważą też odległości. Kwadrat bardzo podnosi duże wartości: w B liść 8 zamienia się w 64 i ciągnie średnią w górę, więc ryzykowne B (2 albo 8) wyprzedza pewniejsze C (5 albo 6). Decyzje expectimaksu na pewno się nie zmienią tylko przy przekształceniu *a*·*x* + *b* z *a* > 0. Dlatego funkcja oceny w grze z losowością musi być proporcjonalna do wartości oczekiwanej, a nie tylko zachowywać kolejność.

Dobra odpowiedź zawiera:

- różnicę między porównywaniem wartości a liczeniem średniej;
- liczby z drzewa 2 (5 i 5,5 przed zmianą, 34 i 30,5 po niej);
- wniosek o skali funkcji oceny.

### 3. Expectimax z losowym przeciwnikiem

Expectimax zakłada, że X gra losowo, więc wybiera ruchy o największej średniej wygranej. Niektóre z nich zostawiają X wygraną, którą dobry gracz by znalazł, a losowy trafia tylko czasem. Dlatego expectimax wygrywa częściej (937 razy), ale w kilku partiach losowy X trafia akurat w taki ruch (6 porażek). Minimaks zakłada, że X gra najlepiej, jak się da, więc nigdy nie ryzykuje: nie przegrywa, ale w 178 partiach zadowala się remisem, którego wcale nie musiał przyjmować.

Dobra odpowiedź zawiera:

- założenie o przeciwniku każdej z metod;
- wyjaśnienie porażek: ruchy dobre średnio, ale z luką, którą losowy gracz czasem trafia;
- uwagę, że zysk zależy od trafności modelu przeciwnika.

### 4. Tablica transpozycji

Do tej samej planszy prowadzi wiele dróg: różne kolejności ruchów i różne wyniki poślizgu. Drzewo całej gry ma rzędu (9!)² liści, a różnych stanów jest tylko 21 645. Tablica sprawia, że każdy stan liczy się raz, więc koszt zależy od liczby stanów, a nie od liczby dróg do nich. Wartości w tablicy liczy się dla jednego gracza, tego, który ma ruch na starcie, i dla jednej gry, z jednym *p*. Tablica pozostawiona z poprzedniego wywołania podałaby wartości z innej gry albo dla przeciwnika, czyli z przeciwnym znakiem.

Dobra odpowiedź zawiera:

- powtarzanie się pozycji jako źródło oszczędności;
- liczbę stanów całej gry albo porównanie z wielkością drzewa;
- dwa powody, dla których stare wartości byłyby złe: inna gra i inny gracz.

### 5. Poślizg tylko na sąsiednie pole

Zmienia się tylko gra: lista wyników w węźle losowym (wybrane pole i wolne pola sąsiednie) i ich prawdopodobieństwa. Trzeba też zdecydować, co się dzieje, gdy wolnego sąsiada nie ma. Najprościej przyjąć, że znak spada wtedy na wybrane pole. `expectiminimax_search` nie zmienia się wcale, bo korzysta tylko z `actions`, `result` i `probability`.

Dobra odpowiedź zawiera:

- zmiany w `actions` i `probability` dla węzłów losowych;
- przypadek bez wolnego sąsiada;
- stwierdzenie, że przeszukiwanie zostaje bez zmian, bo zna grę tylko przez jej interfejs.
