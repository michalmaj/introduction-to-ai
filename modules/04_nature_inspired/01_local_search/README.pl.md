[English](README.md) | **Polski**

# Lekcja 4.1 — Przeszukiwanie lokalne i symulowane wyżarzanie

**Core** · Wymagania: 2.5 Porównanie strategii przeszukiwania (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz problem przez pełny stan, funkcję celu i sąsiedztwo zamiast przez ciąg akcji;
- prześledzisz ręcznie wspinaczkę z ruchami 2-opt i wskażesz optimum lokalne;
- policzysz prawdopodobieństwo przyjęcia gorszego rozwiązania w symulowanym wyżarzaniu;
- zaimplementujesz wspinaczkę i symulowane wyżarzanie dla kolejności kompletacji zamówienia;
- wyjaśnisz, dlaczego metody lokalne nie dają gwarancji optymalności i kiedy mimo to wystarczają.

## Problem

Robot magazynowy dostaje zamówienie: listę pól przy regałach, z których ma zabrać towar. Wyjeżdża z doku, odwiedza wszystkie pola w dowolnej kolejności i wraca. Od kolejności zależy, ile przejedzie. To prawie ten sam problem co zbieranie paczek z lekcji 2.5 (i opcjonalnej 2.7) (tam robot nie wracał do doku), tylko dużo większy.

W lekcji 2.5 A\* rozwiązywał go dokładnie: stanem była para (pole robota, zbiór paczek, które jeszcze leżą). Przy sześciu paczkach potrzebował ponad 6800 rozwinięć, a z każdą kolejną paczką mniej więcej dwa razy więcej. Prawdziwe zamówienie ma kilkadziesiąt pozycji. Dla 40 pól jest 40! ≈ 8 · 10<sup>47</sup> kolejności. Algorytm dokładny z najlepszą znaną gwarancją czasu w najgorszym przypadku, programowanie dynamiczne Helda–Karpa, w czystym Pythonie rozwiązuje zamówienie z 16 polami w niecałe pół sekundy, ale każde dwa pola więcej wydłużają czas mniej więcej pięciokrotnie. Dla 40 pól liczyłby latami i zabrakłoby mu pamięci.

Potrzebujemy metody, która szybko znajdzie **dobrą** trasę, nawet jeśli nie umie udowodnić, że jest **najlepsza**.

## Intuicja

Zamiast budować trasę krok po kroku, weź od razu jakąkolwiek całą trasę i poprawiaj ją. Jeśli niewielka zmiana skraca trasę, przyjmij ją. Powtarzaj, dopóki żadna niewielka zmiana nie pomaga.

Wyobraź sobie, że chodzisz we mgle po górach i chcesz dojść jak najniżej. Widzisz tylko ziemię wokół siebie, więc idziesz tam, gdzie teren najbardziej opada. Dojdziesz do dna doliny, ale nie wiesz, czy za grzbietem nie ma głębszej. Tak działa **przeszukiwanie lokalne**: pamięta tylko bieżące rozwiązanie i patrzy tylko na jego sąsiadów. Dlatego jest szybkie i zużywa mało pamięci, ale może utknąć.

Symulowane wyżarzanie dodaje do tego odrobinę przypadku. Czasem idzie pod górę, żeby przejść przez grzbiet do innej doliny. Na początku robi to często, a z czasem coraz rzadziej.

## Model formalny i pseudokod

### Sformułowanie przez pełny stan

W module 2 stan opisywał **część** rozwiązania (gdzie jest robot, co już zebrał), a akcje dokładały do niego kolejne kroki. To **sformułowanie przyrostowe**. Przeszukiwanie lokalne używa **sformułowania przez pełny stan** (*complete-state formulation*): stanem jest całe rozwiązanie, tu cała trasa, a sąsiedzi to trasy, które różnią się od niej niewiele. To ten sam problem w nowej reprezentacji. Nie szukamy drogi do celu, tylko najlepszego stanu.

Zamówienie ma przystanki ponumerowane 1…*n*, a dok ma numer 0. Trasa to lista numerów przystanków, każdy dokładnie raz. Dok pomijamy, bo każda trasa zaczyna się i kończy w doku. Odległość *d*(*a*, *b*) to liczba kroków robota między polami, policzona przez BFS z lekcji 2.2. **Funkcja celu** to długość trasy [*t*<sub>0</sub>, …, *t*<sub>*n*−1</sub>]:

*L* = *d*(0, *t*<sub>0</sub>) + *d*(*t*<sub>0</sub>, *t*<sub>1</sub>) + … + *d*(*t*<sub>*n*−1</sub>, 0).

Chcemy ją zminimalizować. Wszystkie stany razem z wartościami funkcji celu tworzą **krajobraz**: dolinami są krótkie trasy, wzgórzami długie.

### Sąsiedztwo

Sąsiedztwo mówi, które trasy uznajemy za bliskie. Dwa naturalne wybory:

- **Zamiana:** dwa przystanki zamieniają się miejscami. Z [1, 2, 3, 4, 5] powstaje na przykład [1, 4, 3, 2, 5].
- **Ruch 2-opt (*i*, *j*):** odwracamy fragment trasy od pozycji *i* do pozycji *j* włącznie. Z [1, 2, 3, 4, 5] ruch (1, 3) daje [1, 4, 3, 2, 5], a ruch (0, 4) odwraca całą trasę.

Pozycje liczymy od 0, a ruchy porządkujemy według *i*, potem według *j*. Oba sąsiedztwa mają po *n*(*n* − 1)/2 sąsiadów. Różnią się tym, co zmieniają. Ruch 2-opt usuwa z trasy tylko dwie krawędzie i wstawia dwie nowe, bo środek fragmentu jedzie się po prostu w drugą stronę. Zamiana zmienia aż cztery krawędzie. Ruch 2-opt umie więc rozplątać trasę, która przecina samą siebie, nie psując reszty. Eksperyment 3 w notebooku pokazuje, ile to daje.

Odległości są symetryczne, więc odwrócenie całej trasy, czyli ruch (0, *n* − 1), daje trasę tej samej długości. Każda trasa ma przynajmniej jednego sąsiada o tej samej długości.

### Wspinaczka

**Wspinaczka** (*hill climbing*) w wersji najstromszej (*steepest ascent*) w każdym kroku sprawdza wszystkich sąsiadów i przechodzi do najlepszego, jeśli jest lepszy od bieżącego stanu. Nazwa pochodzi od maksymalizacji. My minimalizujemy długość, więc schodzimy w dół, ale algorytm jest ten sam.

```text
function BEST-NEIGHBOUR(problem, tour) returns a move or None
    best_length ← L(tour); best_move ← None
    for i ← 0 to n − 2 do
        for j ← i + 1 to n − 1 do
            length ← L(2-OPT(tour, i, j))
            if length < best_length then
                best_length ← length; best_move ← (i, j)
    return best_move

function HILL-CLIMBING(problem, tour) returns a tour
    loop
        move ← BEST-NEIGHBOUR(problem, tour)
        if move = None then return tour
        tour ← 2-OPT(tour, move)
```

Porównanie jest ostre (`<`). Dlatego z dwóch równie dobrych ruchów zostaje pierwszy w kolejności, a sąsiad tej samej długości nie liczy się jako poprawa. Bez tego wspinaczka chodziłaby w nieskończoność między trasą a jej odwróceniem.

### Optima lokalne, plateau i restarty

Wspinaczka kończy się w **optimum lokalnym**: w stanie, od którego żaden sąsiad nie jest lepszy. Nie musi to być **optimum globalne**, czyli najlepszy stan w ogóle. Krajobraz ma też **plateau**, czyli obszary, w których wielu sąsiadów ma tę samą wartość. Wspinaczka nie wie wtedy, dokąd iść.

Dwa proste lekarstwa:

- **Ruchy boczne:** pozwalamy przejść do sąsiada tej samej wartości, ale ograniczoną liczbę razy z rzędu. Bez limitu algorytm mógłby krążyć po plateau w nieskończoność.
- **Losowe restarty** (*random-restart hill climbing*): uruchamiamy wspinaczkę wiele razy z losowych tras i bierzemy najlepszy wynik. Jeśli jedna wspinaczka trafia w optimum globalne z prawdopodobieństwem *p*, to *k* niezależnych restartów trafia w nie co najmniej raz z prawdopodobieństwem 1 − (1 − *p*)<sup>*k*</sup>.

### Symulowane wyżarzanie

Wyżarzanie to proces z metalurgii: rozgrzany metal stygnie powoli, a jego atomy mają czas ułożyć się w stan o niskiej energii. **Symulowane wyżarzanie** (*simulated annealing*) przenosi ten pomysł na przeszukiwanie. W każdym kroku losuje jednego sąsiada, zamiast sprawdzać wszystkich. Lepszego sąsiada przyjmuje zawsze, a gorszego tylko z pewnym prawdopodobieństwem. Jeśli nowa trasa jest dłuższa o Δ > 0, to przy temperaturze *T* przyjmuje ją z prawdopodobieństwem

*P* = e<sup>−Δ/*T*</sup>.

Przy wysokiej temperaturze *P* jest bliskie 1 i algorytm błądzi prawie losowo. Przy niskiej *P* jest bliskie 0 i algorytm zachowuje się jak wspinaczka z losowo wybieranymi ruchami. Im większe pogorszenie, tym mniejsza szansa. Kilka wartości:

| Δ | *T* = 10 | *T* = 2 | *T* = 0,5 |
|---|---|---|---|
| 1 | 0,905 | 0,607 | 0,135 |
| 5 | 0,607 | 0,082 | 0,000 05 |
| 20 | 0,135 | 0,000 05 | ≈ 0 |

Temperaturę wyznacza **schemat chłodzenia** (*schedule*): funkcja numeru kroku *t*. Używamy schematu wykładniczego z AIMA: *T*(*t*) = *k*·e<sup>−λ*t*</sup> dla *t* < limitu, a potem 0. W pakiecie kursu to `exponential_schedule(k, lam, limit)`. Gdy temperatura spada do zera, algorytm kończy pracę.

```text
function SIMULATED-ANNEALING(problem, tour, schedule, rng) returns a tour
    current ← tour; best ← tour
    L_current ← L(tour); L_best ← L_current
    for t ← 1, 2, … do
        T ← schedule(t)
        if T = 0 then return best
        (i, j) ← a random move drawn with rng
        next ← 2-OPT(current, i, j)
        L_next ← L(next)                        ▷ the only measurement in a step
        Δ ← L_next − L_current
        if Δ ≤ 0 or rng.random() < e^(−Δ/T) then
            current ← next; L_current ← L_next
            if L_current < L_best then best ← current; L_best ← L_current
```

To pseudokod z AIMA (rys. 4.5) z jedną zmianą: AIMA zwraca na końcu bieżący stan, a my najlepszy, jaki algorytm widział. Pod koniec temperatura jest niska, więc zwykle to ten sam stan, ale przy zbyt krótkim chłodzeniu bieżąca trasa może być gorsza od najlepszej, a pamiętanie najlepszej nic nie kosztuje.

Teoria mówi, że jeśli temperatura spada dostatecznie wolno, wyżarzanie znajdzie optimum globalne z prawdopodobieństwem dążącym do 1. „Dostatecznie wolno” oznacza jednak zwykle czas dłuższy niż przegląd wszystkich stanów. W praktyce dobiera się schemat eksperymentalnie.

### Eksploracja i eksploatacja

Wspinaczka tylko **eksploatuje**: idzie tam, gdzie od razu jest lepiej. Losowe restarty i gorsze ruchy w wyżarzaniu to **eksploracja**: sprawdzanie miejsc, które teraz wyglądają gorzej, ale mogą prowadzić do lepszych. Jeśli robiłeś opcjonalną lekcję 3.8, ten sam kompromis widziałeś we wzorze UCB1. Temperatura w wyżarzaniu przesuwa go w czasie: na początku dużo eksploracji, na końcu prawie sama eksploatacja. W kolejnych lekcjach modułu zobaczysz jeszcze inne pokrętła tego samego kompromisu.

### Przeszukiwanie lokalne w problemach z ograniczeniami

Przeszukiwanie lokalne działa też na problemach z modułu 3. Klasyczny przykład z AIMA to 8 hetmanów: stanem jest plansza z jednym hetmanem w każdej kolumnie, sąsiadem jest plansza z jednym hetmanem przesuniętym w obrębie swojej kolumny, a funkcja celu to liczba par hetmanów, które się atakują. Najstromsza wspinaczka rozwiązuje tylko około 14% losowych plansz, a pracę kończy średnio po 3–4 ruchach, niezależnie od tego, czy jej się udało. Ze 100 ruchami bocznymi rozwiązuje ich około 94%.

Dla problemów z ograniczeniami AIMA podaje metodę **min-conflicts**: zacznij od pełnego przypisania, a potem w każdym kroku weź losową zmienną, która narusza jakieś ograniczenie, i nadaj jej wartość łamiącą najmniej ograniczeń. Rozwiązuje 1000 hetmanów w kilkuset krokach, a w lekcji 3.5 nawet backtracking z MRV i forward checking potrzebował przy 20 hetmanach ponad stu przypisań. Min-conflicts nie zastępuje jednak backtrackingu: nie umie stwierdzić, że rozwiązania nie ma.

### Ograniczenia

- **Brak gwarancji.** Przeszukiwanie lokalne nie wie, czy znalazło optimum. Nie umie też dowieść, że problem nie ma rozwiązania.
- **Zależność od sąsiedztwa.** Złe sąsiedztwo tworzy krajobraz pełen optimów lokalnych. Wybór sąsiedztwa często waży więcej niż wybór algorytmu.
- **Parametry.** Wyżarzanie wymaga dobrania temperatury początkowej i tempa chłodzenia, a dobre wartości zależą od problemu.
- **Losowość.** Wynik zależy od ziarna, więc metody porównuje się na wielu uruchomieniach, a nie na jednym.

## Prześledź ręcznie

### Przykład rozwiązany

Zamówienie z czterema polami. Na mapie D to dok, a cyfry to numery przystanków:

<!-- generated:picking-map example=two_opt_worked -->
```text
##########################################
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##3##.##.##.##.##.##.##.##.##.##.##.##.#
#2##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##1##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##4##.##.##.##.##.##.##.##.##.##.##.#
#D.......................................#
##########################################
```
<!-- /generated -->

Odległości (0 to dok):

<!-- generated:distance-table example=two_opt_worked -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 15 | 8 | 12 | 7 |
| **1** | 15 | 0 | 13 | 11 | 8 |
| **2** | 8 | 13 | 0 | 6 | 13 |
| **3** | 12 | 11 | 6 | 0 | 11 |
| **4** | 7 | 8 | 13 | 11 | 0 |
<!-- /generated -->

Wspinaczka startuje z trasy [1, 2, 3, 4]. W każdym kroku sprawdza sześć ruchów 2-opt i wybiera najkrótszego sąsiada (pogrubiony):

<!-- generated:two-opt-table example=two_opt_worked lang=pl -->
**Krok 1.** Trasa [1, 2, 3, 4], długość 52.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [2, 1, 3, 4] | 50 |
| **(0, 2)** | **[3, 2, 1, 4]** | **46** |
| (0, 3) | [4, 3, 2, 1] | 52 |
| (1, 2) | [1, 3, 2, 4] | 52 |
| (1, 3) | [1, 4, 3, 2] | 48 |
| (2, 3) | [1, 2, 4, 3] | 64 |

Najkrótszy sąsiad: ruch (0, 2), długość 46 < 52.

**Krok 2.** Trasa [3, 2, 1, 4], długość 46.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| **(0, 1)** | **[2, 3, 1, 4]** | **40** |
| (0, 2) | [1, 2, 3, 4] | 52 |
| (0, 3) | [4, 1, 2, 3] | 46 |
| (1, 2) | [3, 1, 2, 4] | 56 |
| (1, 3) | [3, 4, 1, 2] | 52 |
| (2, 3) | [3, 2, 4, 1] | 54 |

Najkrótszy sąsiad: ruch (0, 1), długość 40 < 46.

**Krok 3.** Trasa [2, 3, 1, 4], długość 40.

| Ruch (i, j) | Trasa | Długość |
|---|---|---|
| (0, 1) | [3, 2, 1, 4] | 46 |
| (0, 2) | [1, 3, 2, 4] | 52 |
| (0, 3) | [4, 1, 3, 2] | 40 |
| (1, 2) | [2, 1, 3, 4] | 50 |
| (1, 3) | [2, 4, 1, 3] | 52 |
| (2, 3) | [2, 3, 4, 1] | 48 |

Żaden sąsiad nie jest krótszy niż 40: to optimum lokalne i wspinaczka się kończy.
<!-- /generated -->

Dwa szczegóły. Ruch (0, 3) zawsze daje tę samą długość co bieżąca trasa, bo odwraca całą trasę. W kroku 2 ruch (0, 2) wraca do trasy startowej, która jest dłuższa, więc wspinaczka jej nie wybierze. Wspinaczka nie potrzebuje pamięci odwiedzonych stanów, bo nigdy nie przechodzi do stanu, który nie jest ostro lepszy.

Wspinaczka zatrzymała się na trasie o długości 40. Przegląd wszystkich 24 kolejności pokazuje, że to też optimum globalne, ale wspinaczka sama tego nie wie.

### Twoja kolej

Inne zamówienie z czterema polami:

<!-- generated:picking-map example=two_opt_exercise -->
```text
##########################################
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##3##.##4##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#........................................#
#.##.##.##.##1##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##.##.##.##.##.##.##.##.##.##.##.##.#
#.##.##2##.##.##.##.##.##.##.##.##.##.##.#
#D.......................................#
##########################################
```
<!-- /generated -->

<!-- generated:distance-table example=two_opt_exercise -->
| | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **0** | 0 | 16 | 7 | 10 | 16 |
| **1** | 16 | 0 | 11 | 12 | 6 |
| **2** | 7 | 11 | 0 | 9 | 9 |
| **3** | 10 | 12 | 9 | 0 | 10 |
| **4** | 16 | 6 | 9 | 10 | 0 |
<!-- /generated -->

1. Wspinaczka startuje z trasy [1, 2, 3, 4]. Policz długości wszystkich sześciu sąsiadów 2-opt i wpisz je w `NEIGHBOUR_LENGTHS`.
2. Który ruch wybierze najstromsza wspinaczka? Wpisz go w `BEST_MOVE`.
3. Kontynuuj wspinaczkę, aż żaden sąsiad nie będzie krótszy. Wpisz długość trasy, na której się zatrzyma, w `LOCAL_OPTIMUM_LENGTH`.
4. Policz prawdopodobieństwo przyjęcia ruchu w wyżarzaniu dla par (Δ, *T*) = (4, 10), (4, 2), (12, 10) i (−6, 2). Wpisz je w `ACCEPTANCE` z dokładnością do czterech miejsc po przecinku. Możesz liczyć w Pythonie: `math.exp(-4 / 10)`.

## Własności

| | Wspinaczka najstromsza | Symulowane wyżarzanie |
|---|---|---|
| Krok | *n*(*n* − 1)/2 ocen trasy | jedna ocena trasy |
| Pamięć | bieżąca trasa | bieżąca i najlepsza trasa |
| Koniec | w optimum lokalnym | gdy temperatura spadnie do zera |
| Optymalność | nie (optimum lokalne) | nie; tylko przy nierealnie wolnym chłodzeniu |
| Losowość | nie (poza wyborem trasy startowej) | tak; wynik zależy od ziarna |

W wersji wzorcowej jedna wspinaczka na zamówieniu z 40 polami i wyżarzanie z 20 000 krokami trwają po około 0,07 s.

## Częste błędy

1. **Odwrócenie o jedno pole za krótkie.** Wycinek `tour[i:j]` nie zawiera pozycji *j*. Ruch odwraca wtedy pozycje *i*…*j* − 1, a ruch (*i*, *i* + 1) nie zmienia niczego.
2. **Zmiana trasy w miejscu.** `two_opt` odwraca fragment w liście, którą dostało, i ją zwraca. Wspinaczka porównuje potem z kolejnymi sąsiadami trasę, która już nie jest bieżąca.
3. **Pierwszy lepszy ruch zamiast najlepszego.** `best_neighbour` zwraca pierwszy ruch, który skraca trasę, zamiast przejrzeć wszystkie. To inny algorytm (wspinaczka „pierwszego wyboru”) i dochodzi do innych optimów lokalnych niż wspinaczka najstromsza.
4. **Odwrócona reguła remisów.** Porównanie `<=` między sąsiadami sprawia, że z dwóch równie dobrych ruchów zostaje ostatni zamiast pierwszego.
5. **Jeden krok zamiast wspinaczki.** `hill_climbing` wykonuje najlepszy ruch raz i zwraca trasę. Trzeba powtarzać, aż `best_neighbour` zwróci `None`.
6. **Zły znak w wykładniku.** `math.exp(delta / temperature)` daje dla Δ > 0 liczbę większą od 1, więc każdy gorszy ruch jest przyjmowany. Przy niskiej temperaturze wynik przekracza zakres liczb zmiennoprzecinkowych i program kończy się błędem `OverflowError`.
7. **Wyżarzanie bez gorszych ruchów.** Przyjmowane są tylko ruchy, które nie wydłużają trasy. To wspinaczka z losowymi ruchami, która utyka w każdym optimum lokalnym bez sąsiadów tej samej długości.
8. **Temperatura, która nie spada.** Temperatura jest odczytana raz, dla *t* = 1, i używana do końca. Algorytm błądzi wtedy przez cały bieg tak, jak na początku.
9. **Zwracanie ostatniej trasy.** Wyżarzanie zwraca bieżącą trasę zamiast najlepszej, jaką widziało. Przy zbyt krótkim chłodzeniu bieżąca trasa może być dużo dłuższa.
10. **Losowość z modułu `random`.** Ruchy lub decyzje o przyjęciu są losowane funkcjami `random.sample` albo `random.random` zamiast metodami `rng`. Bieg z tym samym ziarnem daje wtedy za każdym razem co innego.
11. **Ta sama trasa mierzona kilka razy.** Wyżarzanie w każdym kroku mierzy od nowa bieżącą trasę, zamiast pamiętać jej długość. Wynik jest ten sam, ale każdy krok zużywa dwa pomiary zamiast jednego, więc budżet, którym eksperymenty porównują metody, przestaje się zgadzać.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: wspinaczka ręcznie

Wypełnij w `task.py` stałe `NEIGHBOUR_LENGTHS`, `BEST_MOVE`, `LOCAL_OPTIMUM_LENGTH` i `ACCEPTANCE` według sekcji „Twoja kolej”. Prawdopodobieństwa test przyjmuje z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` pięć funkcji:

- `two_opt(tour, i, j)`: nowa trasa z odwróconymi pozycjami *i*…*j*; trasa `tour` się nie zmienia;
- `best_neighbour(problem, tour)`: ruch (*i*, *j*) prowadzący do najkrótszego sąsiada, jeśli jest ostro krótszy od `tour`, a w przeciwnym razie `None`. Z równych ruchów zostaje pierwszy;
- `hill_climbing(problem, tour)`: najstromsza wspinaczka od `tour`, zwraca optimum lokalne;
- `acceptance_probability(delta, temperature)`: 1 dla Δ ≤ 0, w przeciwnym razie e<sup>−Δ/*T*</sup>;
- `simulated_annealing(problem, tour, schedule, rng)`: wyżarzanie według pseudokodu, zwraca najlepszą trasę, jaką widziało.

Trasy mierz wyłącznie metodą `problem.tour_length(tour)`. Testy liczą te pomiary, więc nie dodawaj odległości samodzielnie. W wyżarzaniu mierz każdą nową trasę raz, a długości bieżącej i najlepszej trasy trzymaj w zmiennych, jak w pseudokodzie: pomiary są budżetem, którym eksperymenty porównują metody. Każdy losowy wybór rób przez `rng`, na przykład `rng.sample(range(n), 2)` i `rng.random()`.

Testy porównują wspinaczkę z wersją wzorcową ruch po ruchu. Wyżarzanie sprawdzają na stałych ziarnach: na zamówieniu z 12 polami (`small_order()`) musi znaleźć najkrótszą trasę, o długości 124, w co najmniej 8 ziarnach na 10.

`task.py` nie importuje `introai.optimize.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/01_local_search
```

Zacznij od `two_opt`, potem `best_neighbour` i `hill_climbing`. Testy wyżarzania mają sens dopiero wtedy, gdy przechodzi `acceptance_probability`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Jakości wyżarzania na innych problemach.** Testy sprawdzają dwa małe problemy. Na dużym zamówieniu Twój schemat chłodzenia może wymagać innych parametrów.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków, ale w notebooku będzie Ci przeszkadzać.
- **Sposobu losowania ruchu.** Testy przyjmują dowolny sposób, o ile korzysta z `rng` i daje każdą parę *i* < *j*.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wyżarzanie wychodzi z optimum lokalnego, a wspinaczka nie.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.optimize.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak szybko rośnie czas dokładnego algorytmu Helda–Karpa z liczbą pól?
2. Gdzie kończy się 30 wspinaczek z losowych tras zamówienia z 40 polami?
3. Które sąsiedztwo, zamiana czy 2-opt, daje krótsze trasy przy tym samym budżecie?
4. Jak temperatura początkowa wpływa na wyżarzanie?
5. Jak radzą sobie wspinaczka i min-conflicts z problemem hetmanów?
6. Jak wygląda najlepsza znaleziona trasa na mapie?

## Pytania kontrolne

1. Dlaczego ruch (0, *n* − 1) nigdy nie zostanie wybrany przez `best_neighbour`? Co by się stało, gdyby porównanie było nieostre?
2. Czym różni się sformułowanie przez pełny stan od sformułowania przyrostowego z modułu 2? Co w każdym z nich jest stanem, a co akcją?
3. Wspinaczka zatrzymała się na trasie o długości 210, a najlepsza znana ma 200. Jakie masz możliwości, żeby dojść niżej, i co każda z nich kosztuje?
4. Dlaczego wyżarzanie przy bardzo wysokiej temperaturze przez cały bieg działa gorzej niż przy umiarkowanej, choć eksploruje więcej?
5. Wyżarzanie i min-conflicts potrafią znaleźć rozwiązanie bardzo dużego problemu. Czego nie potrafią, a co potrafi przeszukiwanie systematyczne, takie jak BFS z modułu 2 albo backtracking z lekcji 3.5?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: dwie pętle w best_neighbour</summary>

Zewnętrzna pętla idzie po *i* od 0 do *n* − 2, wewnętrzna po *j* od *i* + 1 do *n* − 1. Zapamiętaj długość bieżącej trasy jako najlepszą dotąd i zmieniaj ją tylko wtedy, gdy sąsiad jest ostro krótszy. Wtedy na końcu wiesz od razu, czy jakikolwiek ruch pomógł.

</details>

<details>
<summary>Podpowiedź 2: losowy ruch</summary>

`i, j = sorted(rng.sample(range(n), 2))` daje dwie różne pozycje w kolejności rosnącej. Każda para pojawia się z tym samym prawdopodobieństwem.

</details>

<details>
<summary>Podpowiedź 3: wyżarzanie nie znajduje krótkich tras</summary>

Sprawdź po kolei: czy temperatura jest odczytywana w każdym kroku, `schedule(t)`, a *t* rośnie; czy gorszy ruch jest przyjmowany z prawdopodobieństwem e<sup>−Δ/*T*</sup>, a nie odrzucany zawsze; czy pamiętasz i zwracasz najlepszą trasę, a nie bieżącą. Jeśli wyniki różnią się między uruchomieniami z tym samym ziarnem, gdzieś korzystasz z modułu `random` zamiast z `rng`.

</details>

## Co zapamiętać

- Przeszukiwanie lokalne pracuje na całych rozwiązaniach: pamięta bieżący stan i przechodzi do jego sąsiadów.
- Wspinaczka zawsze kończy w optimum lokalnym, które nie musi być globalnym. Ruchy boczne i losowe restarty pomagają, ale niczego nie gwarantują.
- Sąsiedztwo definiuje krajobraz. Dla tras 2-opt działa dużo lepiej niż zamiana dwóch przystanków.
- Symulowane wyżarzanie przyjmuje gorsze rozwiązania z prawdopodobieństwem e<sup>−Δ/*T*</sup>, a temperatura spada według schematu chłodzenia.
- Metody lokalne nie dowodzą optymalności ani tego, że rozwiązania nie ma. Za to działają tam, gdzie metody dokładne już nie dają rady.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/01_local_search/](../../../solutions/04_nature_inspired/01_local_search/).
- Lekcja 4.2 zamiast jednej trasy rozwija całą populację tras: to algorytm genetyczny. Ruch 2-opt wróci tam jako mutacja.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 4.1 (przeszukiwanie lokalne) i 6.4 (min-conflicts).
- S. Kirkpatrick, C. D. Gelatt, M. P. Vecchi, *Optimization by simulated annealing*, Science 220(4598), 1983, s. 671–680.
- N. Metropolis i in., *Equation of state calculations by fast computing machines*, The Journal of Chemical Physics 21(6), 1953, s. 1087–1092.
- G. A. Croes, *A method for solving traveling-salesman problems*, Operations Research 6(6), 1958, s. 791–812.
- M. Held, R. M. Karp, *A dynamic programming approach to sequencing problems*, Journal of the Society for Industrial and Applied Mathematics 10(1), 1962, s. 196–210.
