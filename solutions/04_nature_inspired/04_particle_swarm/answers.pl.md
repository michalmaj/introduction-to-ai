[English](answers.md) | **Polski**

# Lekcja 4.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/04_nature_inspired/04_particle_swarm/README.pl.md).

## Część A

Odpowiedź:

```python
VELOCITY_AFTER = [2.3, 2.65]
POSITION_AFTER = [6.3, 12.0]
```

<!-- generated:pso-table example=pso_exercise lang=pl -->
w = 0,5, c1 = 1,5, c2 = 1,5. Granice: pierwsza współrzędna od 0 do 20, druga od 0 do 12.

| Wymiar | x | v | p | g | r1 | r2 | w·v | c1·r1·(p − x) | c2·r2·(g − x) | nowe v | nowe x |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 1 | 5 | 8 | 0,4 | 0,2 | 0,5 | 0,6 | 1,2 | 2,3 | 6,3 |
| 2 | 11 | 2 | 12 | 12 | 0,5 | 0,6 | 1 | 0,75 | 0,9 | 2,65 | 13,65 → 12 |
<!-- /generated -->

W drugim wymiarze cząstka chciałaby dolecieć do 13,65, ale hala kończy się na 12, więc pozycja zostaje przycięta do 12. Prędkość zostaje 2,65: przycięcie zmienia tylko pozycję. W następnym kroku bezwładność znów pchnie cząstkę w ścianę, dopóki przyciąganie najlepszych pozycji jej nie zawróci.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `update_velocity` i `move` zwracają nowe listy, a `pso` zapisuje najlepsze pozycje jako kopie (`list(x)`).

Alternatywy:

- [velocity_zeroed_at_the_wall.py](alternatives/velocity_zeroed_at_the_wall.py) zeruje prędkość w wymiarze, w którym cząstka dotknęła ściany. Na zadaniu ze stacjami taki rój częściej kończy w gorszym układzie (2,453), ale nadal mieści się w progu testu.
- [synchronous_update.py](alternatives/synchronous_update.py) aktualizuje najlepszą pozycję roju dopiero po ruchu wszystkich cząstek, więc w jednej iteracji wszystkie podążają za tym samym *g*.
- [random_initial_velocities.py](alternatives/random_initial_velocities.py) zaczyna od małych losowych prędkości zamiast od zera.

## Pytania kontrolne

### 1. Dlaczego nie wspinaczka 2-opt

Ruch 2-opt odwraca fragment permutacji, a tu nie ma permutacji, tylko sześć liczb rzeczywistych. Pozycji jest nieskończenie wiele, więc nie da się wypisać wszystkich sąsiadów i wybrać najlepszego. Można halę zamienić w siatkę, na przykład co 10 cm, i przesuwać stacje o jedno pole, ale wtedy wynik zależy od gęstości siatki, a sąsiedztwo i tak trzeba zaprojektować od nowa. PSO pracuje bezpośrednio na liczbach rzeczywistych i potrzebuje tylko wartości funkcji kosztu.

Dobra odpowiedź zawiera:

- różnicę między permutacją a wektorem liczb rzeczywistych;
- nieskończenie wiele sąsiadów w przestrzeni ciągłej;
- uwagę o dyskretyzacji i jej koszcie.

### 2. Cząstka w najlepszym miejscu

Gdy *x* = *p* = *g*, składniki pamięci i roju wynoszą zero, bo (*p* − *x*) = (*g* − *x*) = 0. Cząstkę porusza tylko bezwładność *w* · *v*. Jeśli jej prędkość też jest bliska zera, cząstka prawie stoi i sprawdza tylko najbliższe otoczenie. Dlatego najlepsza cząstka roju niewiele eksploruje, a nowe obszary oglądają głównie inne cząstki, które dopiero lecą w stronę *g*.

Dobra odpowiedź zawiera:

- wyzerowanie dwóch składników;
- rolę bezwładności jako jedynej siły;
- wniosek, że eksplorują głównie pozostałe cząstki.

### 3. Po co *r*<sub>1</sub> i *r*<sub>2</sub>

Liczby losowe sprawiają, że każda cząstka i każdy wymiar dostają w każdym kroku inną mieszankę przyciągania przez *p* i przez *g*. Cząstki krążą wokół najlepszych pozycji, zamiast lecieć prosto w ich stronę, a rój bada otoczenie. Gdyby *r*<sub>1</sub> = *r*<sub>2</sub> = 0,5 zawsze, ruch byłby deterministyczny i we wszystkich wymiarach taki sam: cząstka leciałaby prosto do ustalonego punktu między *p* a *g*. Rój szybciej by się zapadł w jedno miejsce i rzadziej znajdował lepsze doliny.

Dobra odpowiedź zawiera:

- rolę losowości w eksploracji;
- skutek stałych wartości: ruch po prostej i szybkie zapadnięcie się roju;
- różne mieszanki w różnych wymiarach.

### 4. Układ 2,453 zamiast 2,38

W gorszym układzie dwa skupiska po lewej stronie hali dzielą jedną stację postawioną między nimi, a każde z dwóch pozostałych ma własną. W najlepszym układzie każde ze skupisk po lewej i skupisko po prawej mają własne stacje, a środkowe skupisko u góry jest podzielone: część stanowisk jeździ do stacji z lewej, część do stacji z prawej. Oba układy są optimami lokalnymi: małe przesunięcie stacji nie pomaga, trzeba przenieść całą stację do innego skupiska. Gdy wszystkie cząstki zbiorą się wokół gorszego układu, żadna nie ma powodu, żeby lecieć daleko.

Co można zrobić:

- uruchomić rój kilka razy z różnymi ziarnami i wziąć najlepszy wynik (jak losowe restarty w 4.1);
- zwiększyć liczbę cząstek albo zaczynać z większą bezwładnością i zmniejszać ją w trakcie;
- zamiast jednej najlepszej pozycji roju dać każdej cząstce najlepszą pozycję jej kilku sąsiadów, żeby informacja rozchodziła się wolniej.

Dobra odpowiedź zawiera:

- opis obu układów na hali;
- wyjaśnienie, dlaczego to optimum lokalne;
- co najmniej dwie z tych możliwości.

### 5. Co łączy bezwładność, temperaturę, mutację i parowanie

Każdy z tych parametrów ustala kompromis między eksploracją a eksploatacją. Duża bezwładność, wysoka temperatura, częsta mutacja i szybkie parowanie każą sprawdzać nowe miejsca. Małe wartości każą trzymać się tego, co już wiadomo. Zbyt mała eksploracja kończy się utknięciem: rojem zebranym w gorszym układzie, wspinaczką w optimum lokalnym, przedwczesną zbieżnością populacji, stagnacją kolonii. Zbyt duża sprawia, że metoda błądzi i nie dopracowuje dobrych rozwiązań.

Dobra odpowiedź zawiera:

- nazwę kompromisu;
- co dzieje się przy zbyt małej i zbyt dużej wartości;
- przykład z co najmniej dwóch lekcji.

## Pomiary z notebooka

Wersja wzorcowa, 30 cząstek przez 200 iteracji (6030 pomiarów), ten sam komputer co przy poprzednich lekcjach:

| Pomiar | Wynik |
|---|---|
| Rastrigin 2D, najlepszy koszt po iteracjach 0 / 10 / 20 / 30 / 40 / 50 (ziarno 0) | 3,617 / 1,163 / 0,386 / 0,048 / 0,001 / 0,000 |
| Rastrigin 2D, 10 ziaren: PSO / przeszukiwanie losowe | 0 we wszystkich / 0,09–1,14 |
| Rastrigin 10D, 10 ziaren: PSO / przeszukiwanie losowe | 4,0–15,9 / 64,8–89,7 |
| Trzy stacje, 20 ziaren | 2,38 w 19, 2,453 w 1 |
| *w* = 0,4: Rastrigin 10D / stacje | 8,0–24,9 / 2,38 w 7 ziarnach na 10 |
| *w* = 0,7298: Rastrigin 10D / stacje | 4,0–15,9 / 2,38 w 9 ziarnach na 10 |
| *w* = 0,9: Rastrigin 10D / stacje | 37,8–63,0 / 2,382–2,457 |
