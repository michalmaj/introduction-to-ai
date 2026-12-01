[English](answers.md) | **Polski**

# Lekcja 4.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/03_ant_colony_optimization/README.pl.md).

## Część A

Odpowiedź:

```python
TRANSITION_PROBABILITIES = {1: 0.1451, 2: 0.3790, 3: 0.1857, 4: 0.2902}
PHEROMONE_AFTER = {
    (0, 1): 0.5,
    (0, 2): 0.3,
    (0, 3): 1.05,
    (1, 2): 0.8,
    (1, 3): 0.55,
    (2, 3): 0.25,
}
```

**Krok mrówki z doku:**

<!-- generated:aco-table example=transition_exercise lang=pl -->
Mrówka jest w doku (0). Do odwiedzenia zostały: 1, 2, 3, 4. α = 1, β = 2.

| Przystanek j | τ | d | η = 1/d | τ^α · η^β | p(j) |
|---|---|---|---|---|---|
| 1 | 2 | 16 | 1/16 | 0,0078 | 0,1451 |
| 2 | 1 | 7 | 1/7 | 0,0204 | 0,3790 |
| 3 | 1 | 10 | 1/10 | 0,0100 | 0,1857 |
| 4 | 4 | 16 | 1/16 | 0,0156 | 0,2902 |

Suma wag: 0,0538. Każde prawdopodobieństwo to waga podzielona przez tę sumę.
<!-- /generated -->

Przystanki 1 i 4 są równie daleko (16), a na krawędzi do 4 jest dwa razy więcej feromonu, więc 4 jest dwa razy bardziej prawdopodobny niż 1. Najbardziej prawdopodobny jest przystanek 2: ma mniej feromonu niż 1 i 4, ale jest najbliżej (7).

**Aktualizacja feromonu:**

<!-- generated:aco-table example=pheromone_exercise lang=pl -->
ρ = 0,5, q = 1. Mrówki: [2, 1, 3] z L = 20.

| Krawędź | τ przed | po parowaniu | dodane | τ po |
|---|---|---|---|---|
| (0, 1) | 1 | 0,5 | — | 0,5 |
| (0, 2) | 0,5 | 0,25 | 0,05 | 0,3 |
| (0, 3) | 2 | 1 | 0,05 | 1,05 |
| (1, 2) | 1,5 | 0,75 | 0,05 | 0,8 |
| (1, 3) | 1 | 0,5 | 0,05 | 0,55 |
| (2, 3) | 0,5 | 0,25 | — | 0,25 |
<!-- /generated -->

Mrówka przejechała dok → 2 → 1 → 3 → dok, więc depozyt 1/20 = 0,05 trafia na krawędzie (0, 2), (1, 2), (1, 3) i (0, 3). Krawędzie (0, 1) i (2, 3) tylko tracą połowę feromonu.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `construct_tour` losuje następny przystanek przez `rng.choices` z prawdopodobieństwami jako wagami. `update_pheromone` zmienia tablicę w miejscu: najpierw parowanie wszystkich pozycji, potem depozyty w obu kierunkach. `ant_colony` pamięta najlepszą trasę ze wszystkich iteracji.

Alternatywy:

- [cumulative_roulette.py](alternatives/cumulative_roulette.py) losuje następny przystanek ruletką napisaną ręcznie: `rng.random()` porównane z sumami częściowymi prawdopodobieństw.
- [rows_rebuilt_in_place.py](alternatives/rows_rebuilt_in_place.py) paruje feromon, podstawiając w każdym wierszu nową listę przez `row[:] = ...`. Wiersze zostają te same, więc tablica i tak zmienia się w miejscu.
- [best_by_min.py](alternatives/best_by_min.py) szuka najlepszej trasy iteracji funkcją `min` i dopiero ją porównuje z najlepszą dotąd.

## Pytania kontrolne

### 1. Dwa razy więcej feromonu

Odległości są równe, więc czynniki η<sup>β</sup> się skracają i zostaje stosunek τ<sup>α</sup>. Przy α = 1 pierwszy przystanek jest dwa razy bardziej prawdopodobny (2<sup>1</sup>), a przy α = 2 cztery razy (2<sup>2</sup>). Większe α sprawia, że różnice feromonu działają silniej, więc kolonia szybciej podąża za tym, co już znalazła.

Dobra odpowiedź zawiera:

- skrócenie się czynnika widoczności;
- wyniki 2 i 4;
- wniosek o roli α: siła, z jaką feromon kieruje mrówkami.

### 2. Po co parowanie

Bez parowania feromon tylko przybywa. Ślady pierwszych, przypadkowych i często słabych tras zostają na zawsze, a różnice między krawędziami rosną bez końca. Parowanie sprawia, że liczy się głównie to, co mrówki znalazły niedawno, więc kolonia może porzucić gorsze drogi. Za szybkie parowanie ma odwrotny skutek: krawędzie, których nikt ostatnio nie użył, szybko tracą prawie cały feromon, a kilka ostatnich tras zaczyna dominować. W eksperymencie 2 przy ρ = 0,8 wszystkie mrówki budowały tę samą trasę już w 25. iteracji. To stagnacja.

Dobra odpowiedź zawiera:

- skutek braku parowania: wieczna pamięć pierwszych tras;
- skutek za szybkiego parowania: stagnacja;
- dane z eksperymentu 2 albo własne wyjaśnienie, jak ρ zmienia stosunki feromonu.

### 3. Kolonia przy α = 0 a heurystyka „najbliższy przystanek”

Heurystyka „najbliższy przystanek” jest deterministyczna: z danego startu zawsze buduje tę samą trasę. Kolonia przy α = 0 też woli bliskie przystanki, ale wybiera losowo, więc każda mrówka buduje inną trasę i czasem trafia lepiej niż heurystyka. Bez feromonu mrówki nie uczą się jednak od siebie: każda iteracja jest nowym, niezależnym losowaniem. W eksperymencie 1 przy α = 0 kolonia znalazła najkrótszą trasę w 4 ziarnach na 10 przy β = 3 i w 8 przy β = 5. Przy α = 1 i β = 3 znalazła ją w 10.

Dobra odpowiedź zawiera:

- determinizm heurystyki a losowość mrówek;
- brak uczenia się bez feromonu;
- dane z eksperymentu 1.

### 4. Który budżet jest uczciwszy

Żaden z nich nie jest uczciwszy sam z siebie. Liczba ocen ma sens, gdy ocena rozwiązania jest droga, na przykład gdy wymaga symulacji całego dnia pracy magazynu albo próby z prawdziwym robotem. Wtedy liczy się, ile rozwiązań metoda musi obejrzeć, a ACO wypada świetnie. Czas ma sens, gdy ocena jest tania, a ograniczeniem jest to, ile wolno liczyć. W magazynie trasę dla zamówienia trzeba wyliczyć w sekundę czy dwie, a długość trasy to tylko suma odległości z tablicy, więc ważniejszy jest czas, a tu wygrywa wyżarzanie. Trzeba też pamiętać, że czas zależy od implementacji: w szybszym języku proporcje mogą być inne.

Dobra odpowiedź zawiera:

- kiedy liczyć oceny, a kiedy czas;
- przykład z magazynu;
- uwagę, że porównanie czasu zależy od implementacji.

### 5. Jak przerwać stagnację

Możliwości:

- **Ograniczenia feromonu** jak w MAX–MIN Ant System: żadna krawędź nie dostaje za dużo ani za mało feromonu, więc mrówki wciąż czasem próbują innych dróg.
- **Wolniejsze parowanie** (mniejsze ρ) albo mniejsze α, żeby feromon słabiej kierował mrówkami.
- **Restart feromonu**, gdy prawie wszystkie mrówki budują tę samą trasę.
- **Przeszukiwanie lokalne:** poprawianie tras mrówek ruchami 2-opt przed odłożeniem feromonu. To samo, co algorytm memetyczny robi z algorytmem genetycznym w lekcji 4.2. Skuteczne warianty ACO dla tras robią właśnie tak.

Dobra odpowiedź zawiera:

- rozpoznanie stagnacji jako przyczyny;
- co najmniej dwie z tych możliwości;
- koszt każdej: więcej parametrów albo więcej obliczeń na iterację.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Ziarna na 10 z trasą 124, α = 0, β = 0 / 1 / 3 / 5 | 0 / 0 / 4 / 8 |
| to samo, α = 1 | 0 / 9 / 10 / 10 |
| to samo, α = 2 | 0 / 7 / 8 / 5 |
| Mrówki z najczęstszą trasą, iteracje 1 / 10 / 25 / 50 / 100, ρ = 0,05 | 5% / 5% / 10% / 10% / 50% |
| to samo, ρ = 0,2 | 5% / 5% / 15% / 80% / 100% |
| to samo, ρ = 0,8 | 5% / 35% / 100% / 100% / 100% |
| 40 pól, 5000 ocen: wspinaczka / wyżarzanie / GA / ACO | 464–612 / 200–212 / 344–430 / 202 |
| 40 pól, około 0,7 s: wspinaczka / wyżarzanie / GA / ACO | 200–206 / 200 / 272–296 / 202 |
