[English](answers.md) | **Polski**

# Lekcja 4.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/01_local_search/README.pl.md).

## Część A

Odpowiedź:

```python
NEIGHBOUR_LENGTHS = {(0, 1): 56, (0, 2): 52, (0, 3): 62, (1, 2): 62, (1, 3): 48, (2, 3): 56}
BEST_MOVE = (1, 3)
LOCAL_OPTIMUM_LENGTH = 44
ACCEPTANCE = [0.6703, 0.1353, 0.3012, 1.0]
```

Cała wspinaczka, krok po kroku:

<!-- generated:two-opt-table example=two_opt_exercise lang=pl -->
**Krok 1.** Trasa [1, 2, 3, 4], długość 62.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [2, 1, 3, 4] | 56 |
| (0, 2) | [3, 2, 1, 4] | 52 |
| (0, 3) | [4, 3, 2, 1] | 62 |
| (1, 2) | [1, 3, 2, 4] | 62 |
| **(1, 3)** | **[1, 4, 3, 2]** | **48** |
| (2, 3) | [1, 2, 4, 3] | 56 |

Najkrótszy sąsiad: ruch (1, 3), długość 48 < 62.

**Krok 2.** Trasa [1, 4, 3, 2], długość 48.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [4, 1, 3, 2] | 50 |
| **(0, 2)** | **[3, 4, 1, 2]** | **44** |
| (0, 3) | [2, 3, 4, 1] | 48 |
| (1, 2) | [1, 3, 4, 2] | 54 |
| (1, 3) | [1, 2, 3, 4] | 62 |
| (2, 3) | [1, 4, 2, 3] | 50 |

Najkrótszy sąsiad: ruch (0, 2), długość 44 < 48.

**Krok 3.** Trasa [3, 4, 1, 2], długość 44.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [4, 3, 1, 2] | 56 |
| (0, 2) | [1, 4, 3, 2] | 48 |
| (0, 3) | [2, 1, 4, 3] | 44 |
| (1, 2) | [3, 1, 4, 2] | 44 |
| (1, 3) | [3, 2, 1, 4] | 52 |
| (2, 3) | [3, 4, 2, 1] | 56 |

Żaden sąsiad nie jest krótszy niż 44: to optimum lokalne i wspinaczka się kończy.
<!-- /generated -->

Na przykład sąsiad (1, 3) to trasa [1, 4, 3, 2]: *d*(0, 1) + *d*(1, 4) + *d*(4, 3) + *d*(3, 2) + *d*(2, 0) = 16 + 6 + 10 + 9 + 7 = 48. Sąsiad (0, 3) ma tę samą długość co start, 62, bo to cała trasa przejechana w drugą stronę. Przegląd wszystkich 24 kolejności potwierdza, że 44 to optimum globalne tego zamówienia.

**Prawdopodobieństwa przyjęcia:**

- Δ = 4, *T* = 10: e<sup>−0,4</sup> ≈ 0,6703;
- Δ = 4, *T* = 2: e<sup>−2</sup> ≈ 0,1353;
- Δ = 12, *T* = 10: e<sup>−1,2</sup> ≈ 0,3012;
- Δ = −6: trasa jest krótsza, więc wyżarzanie przyjmuje ją zawsze, z prawdopodobieństwem 1.

To samo pogorszenie o 4 jest przyjmowane w 67% przypadków przy *T* = 10, a tylko w 14% przy *T* = 2.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `best_neighbour` porównuje ostro (`<`), więc z równych ruchów zostaje pierwszy, a sąsiad tej samej długości nie jest poprawą. `simulated_annealing` losuje ruch przez `sorted(rng.sample(range(n), 2))` i pamięta najlepszą trasę, jaką widziało.

Alternatywy:

- [min_with_key.py](alternatives/min_with_key.py) wybiera najkrótszego sąsiada funkcją `min`. Przy remisie `min` zwraca pierwszy element, więc reguła remisów jest zachowana.
- [recursive_hill_climbing.py](alternatives/recursive_hill_climbing.py) zapisuje wspinaczkę rekurencyjnie: optimum lokalne od trasy to optimum lokalne od jej najlepszego sąsiada.
- [rejection_sampled_moves.py](alternatives/rejection_sampled_moves.py) losuje *i* i *j* osobno, aż będą różne. Strumień liczb losowych jest wtedy inny, więc przy tym samym ziarnie wyniki też są inne, ale testy na to pozwalają.
- [acceptance_for_every_move.py](alternatives/acceptance_for_every_move.py) losuje liczbę dla każdego ruchu, także krótszego. Dla Δ ≤ 0 prawdopodobieństwo wynosi 1, więc taki ruch i tak zawsze przechodzi.

## Pytania kontrolne

### 1. Ruch (0, *n* − 1)

Ruch (0, *n* − 1) odwraca całą trasę. Odległości są symetryczne, więc trasa przejechana w drugą stronę ma tę samą długość. `best_neighbour` przyjmuje tylko sąsiada ostro krótszego, więc tego ruchu nigdy nie wybierze. Przy porównaniu nieostrym w optimum lokalnym zawsze znalazłby się „równie dobry” ruch, więc `best_neighbour` nigdy nie zwróciłoby `None`, a wspinaczka przełączałaby się bez końca między trasą a jej odwróceniem.

Dobra odpowiedź zawiera:

- spostrzeżenie, że odwrócenie całej trasy nie zmienia długości (symetria odległości);
- rolę ostrego porównania jako warunku zatrzymania;
- skutek porównania nieostrego: pętla bez końca.

### 2. Pełny stan a sformułowanie przyrostowe

W module 2 stan to część rozwiązania, na przykład para (pole robota, paczki, które jeszcze leżą), a akcja to jeden krok robota albo podniesienie paczki. Rozwiązaniem jest ciąg akcji od stanu początkowego do celu. W przeszukiwaniu lokalnym stan to całe rozwiązanie, czyli cała trasa, a „akcja” to przejście do sąsiada, na przykład ruch 2-opt. Każdy stan jest od razu poprawnym rozwiązaniem, tylko lepszym albo gorszym. Nie ma celu do osiągnięcia, jest funkcja celu do zminimalizowania.

Dobra odpowiedź zawiera:

- czym jest stan i akcja w obu sformułowaniach;
- spostrzeżenie, że w pełnym stanie każdy stan jest rozwiązaniem;
- zmianę pytania: z „jak dojść do celu” na „który stan jest najlepszy”.

### 3. Jak zejść poniżej 210

Możliwości:

- **Losowe restarty:** więcej wspinaczek z losowych tras. W eksperymencie 2 do 200 doszły 3 wspinaczki na 30, więc kilkadziesiąt restartów prawie na pewno tam trafi. Koszt: każda wspinaczka na 40 polach to kilkadziesiąt tysięcy ocen tras.
- **Ruchy boczne:** pozwolić przejść do sąsiada tej samej długości. Pomaga na plateau, ale wymaga limitu, żeby nie krążyć w nieskończoność.
- **Wyżarzanie:** przyjmować gorsze trasy z prawdopodobieństwem e<sup>−Δ/*T*</sup>. Koszt: trzeba dobrać schemat chłodzenia.
- **Lepsze sąsiedztwo:** na przykład ruchy, które przenoszą cały fragment trasy w inne miejsce (3-opt). Koszt: więcej sąsiadów do sprawdzenia w każdym kroku.

Dobra odpowiedź zawiera:

- co najmniej dwie z tych możliwości;
- dla każdej jej koszt, w czasie albo w parametrach do dobrania;
- uwagę, że żadna nie daje gwarancji, że 200 to optimum.

### 4. Zbyt wysoka temperatura

Przy bardzo wysokiej temperaturze e<sup>−Δ/*T*</sup> jest bliskie 1 nawet dla dużych pogorszeń, więc wyżarzanie przyjmuje prawie każdy ruch i zachowuje się jak błądzenie losowe. Eksploruje dużo, ale nie eksploatuje: nie schodzi do dna żadnej doliny. W eksperymencie 4 przy *k* = 200 temperatura pod koniec biegu wynosi jeszcze około 1,3, więc trasa dłuższa o 2 jest przyjmowana z prawdopodobieństwem około 0,2. Najlepsze trasy z pięciu ziaren miały długości od 206 do 238, a przy *k* = 20 od 200 do 204. Wyżarzanie potrzebuje końcowej fazy, w której temperatura jest na tyle niska, że algorytm prawie tylko schodzi w dół.

Dobra odpowiedź zawiera:

- zachowanie przy wysokiej temperaturze: prawie każdy ruch przyjęty;
- brak fazy schodzenia w dół na końcu biegu;
- liczby z eksperymentu 4 albo własne obliczenie e<sup>−Δ/*T*</sup>.

### 5. Czego nie potrafią metody lokalne

Wyżarzanie i min-conflicts nie dowodzą niczego. Nie wiedzą, czy znalezione rozwiązanie jest optymalne, a jeśli problem nie ma rozwiązania, będą go szukać do wyczerpania limitu kroków. Backtracking z lekcji 3.5 przegląda przestrzeń systematycznie, więc jeśli skończy bez rozwiązania, to wiadomo, że go nie ma. Tak w lekcji 3.5 wyszło, że mapy Polski nie da się pokolorować trzema kolorami.

Dobra odpowiedź zawiera:

- brak dowodu optymalności i brak dowodu, że rozwiązania nie ma;
- kompletność backtrackingu jako źródło takiego dowodu;
- przykład problemu bez rozwiązania.

## Pomiary z notebooka

Wersja wzorcowa, zamówienie z 40 polami (najlepsza znana trasa: 200), ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Held–Karp, 8 / 10 / 12 / 14 / 16 pól | 0,000 / 0,003 / 0,015 / 0,08 / 0,44 s |
| 30 wspinaczek z losowych tras | długości 200–218; do 200 doszły 3 |
| Restarty, 50 000 ocen, zamiana | 282, 284, 310, 316, 342 |
| Restarty, 50 000 ocen, 2-opt | 202, 208, 214, 218, 218 |
| Wyżarzanie, 20 000 kroków, *k* = 1 / 20 / 200 | 200–204 / 200–204 / 206–238 |
| 8 hetmanów, wspinaczka bez ruchów bocznych / ze 100 | 14,8% / 94,6% z 500 plansz |
| Min-conflicts, 1000 hetmanów | 712 kroków, 0,12 s |

Każde dwa pola więcej wydłużają czas Helda–Karpa około pięciokrotnie. Dla 40 pól daje to rząd 10<sup>8</sup> sekund, czyli lata, a słownik `best` miałby około 2 · 10<sup>13</sup> wpisów.
