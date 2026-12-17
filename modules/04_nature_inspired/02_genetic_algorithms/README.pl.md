[English](README.md) | **Polski**

# Lekcja 4.2 — Algorytmy genetyczne

**Core** · Wymagania: 4.1 Przeszukiwanie lokalne i symulowane wyżarzanie (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz algorytm genetyczny: populację, kodowanie, przystosowanie, selekcję, krzyżowanie, mutację i elityzm;
- wykonasz ręcznie krzyżowanie porządkowe (OX), selekcję turniejową i ruletkę;
- wyjaśnisz, dlaczego zwykłe krzyżowanie psuje trasy i jak naprawia to krzyżowanie porządkowe;
- zaimplementujesz algorytm genetyczny dla kolejności kompletacji zamówienia;
- uczciwie porównasz go z wyżarzaniem z lekcji 4.1 i wyjaśnisz wynik.

## Problem

W lekcji 4.1 przeszukiwanie lokalne pamiętało jedną trasę i poprawiało ją małymi krokami. Wspinaczka z losowymi restartami to w gruncie rzeczy wiele niezależnych prób, które nic sobie nie mówią. Co by było, gdyby wiele tras szukało naraz i dzieliło się tym, co znalazły?

Taki pomysł podsuwa ewolucja. Organizmy, które lepiej pasują do środowiska, częściej mają potomstwo. Potomstwo dziedziczy cechy obojga rodziców, a od czasu do czasu pojawia się mutacja. Po wielu pokoleniach populacja jest lepiej przystosowana, choć nikt jej nie projektował. John Holland opisał ten mechanizm jako metodę obliczeniową w latach 70. i nazwał go **algorytmem genetycznym** (*genetic algorithm*, GA).

Zadanie jest to samo co w lekcji 4.1: najkrótsza trasa robota przez wszystkie pola zamówienia.

## Intuicja

Mamy populację, na przykład 60 tras. Krótkie trasy częściej zostają rodzicami. Z dwóch rodziców powstaje dziecko, które bierze fragment jednej trasy i kolejność pozostałych przystanków z drugiej. Jeśli jeden rodzic dobrze obsługuje lewą część magazynu, a drugi prawą, dziecko ma szansę dostać obie dobre części naraz. Czasem dziecko dostaje też drobną losową zmianę, mutację, żeby populacja nie utknęła w tym, co już zna. Z dzieci powstaje następne pokolenie, a najlepsza trasa przechodzi do niego bez zmian.

Przeszukiwanie lokalne idzie od jednego rozwiązania do sąsiedniego. Algorytm genetyczny łączy rozwiązania, które mogą być od siebie daleko.

## Model formalny i pseudokod

### Populacja, kodowanie i przystosowanie

**Osobnik** to jedno rozwiązanie. Jego zapis, na którym działają operatory, to **genotyp**, a rozwiązanie, które ten zapis opisuje, to **fenotyp**. U nas genotyp to lista numerów przystanków, na przykład [3, 1, 4, 2], a fenotyp to przejazd robota: dok, pole 3, pole 1, pole 4, pole 2, dok. Taki genotyp to **permutacja**: każdy przystanek występuje dokładnie raz. Wybór kodowania decyduje o tym, jakie operatory mają sens. Tak jest w całym kursie: od reprezentacji zależy, co algorytm może z nią zrobić.

**Funkcja przystosowania** (*fitness*) mówi, jak dobry jest osobnik. Algorytmy genetyczne tradycyjnie ją maksymalizują, a my minimalizujemy długość trasy *L*. Tam, gdzie potrzebna jest liczba dodatnia, która rośnie z jakością, bierzemy przystosowanie 1/*L*. Tam, gdzie wystarczy porównanie, po prostu porównujemy długości: krótsza trasa jest lepsza.

### Selekcja

Selekcja wybiera rodziców. Lepsze osobniki mają być wybierane częściej, ale nie wyłącznie, bo wtedy populacja szybko stałaby się jednolita.

- **Ruletka** (*fitness-proportionate selection*): osobnik *k* zostaje wybrany z prawdopodobieństwem równym jego przystosowaniu podzielonemu przez sumę przystosowań. Dla tras o długościach 20 i 40 przystosowania to 1/20 i 1/40, więc pierwsza trasa jest wybierana dwa razy częściej niż druga.
- **Turniej** (*tournament selection*): losujemy *k* osobników i wybieramy najlepszego z nich. Nie potrzebuje dodatniego przystosowania ani sumowania, a siłę selekcji łatwo regulować przez *k*. W tej lekcji wylosowanych zawodników dostajesz jako listę indeksów. Wygrywa ten z najkrótszą trasą, a przy remisie ten, który stoi na liście wcześniej.
- **Ranking:** prawdopodobieństwo zależy od miejsca w rankingu, a nie od wartości przystosowania. Wspominamy o nim tylko dla porządku.

### Krzyżowanie

**Krzyżowanie** (*crossover*) tworzy dziecko z dwóch rodziców. W przykładzie z AIMA osobnik w problemie 8 hetmanów to ciąg 8 cyfr: cyfra na pozycji *c* to wiersz hetmana w kolumnie *c*. **Krzyżowanie jednopunktowe** wybiera punkt cięcia i skleja początek pierwszego rodzica z końcem drugiego. Z rodziców 32752411 i 24748552 z cięciem po trzeciej cyfrze powstaje 32748552. Każdy ciąg cyfr jest poprawnym ustawieniem hetmanów, więc to działa.

Dla tras to nie działa. Z rodziców [1, 2, 3, 4] i [4, 3, 2, 1] z cięciem po drugiej pozycji powstaje [1, 2, 2, 1]: przystanki 1 i 2 są dwa razy, a 3 i 4 wcale. Takie dziecko nie jest trasą. Eksperyment 1 w notebooku pokazuje, że przy 12 przystankach dotyczy to niemal każdego dziecka.

**Krzyżowanie porządkowe** (*order crossover*, OX) zachowuje permutację. Dla rodziców *p*<sub>1</sub>, *p*<sub>2</sub> i punktów cięcia *i* ≤ *j*:

1. Dziecko dostaje fragment *p*<sub>1</sub>[*i*…*j*] na tych samych pozycjach.
2. Bierzemy geny *p*<sub>2</sub> zaczynając od pozycji *j* + 1, z zawinięciem na początek listy, i pomijamy te, które już są w dziecku.
3. Wstawiamy je po kolei na wolne pozycje, też od *j* + 1 z zawinięciem.

Dziecko dziedziczy więc fragment trasy jednego rodzica i kolejność pozostałych przystanków z drugiego. Krzyżowanie nie zmienia rodziców: oba zostają w populacji i mogą zostać wybrane jeszcze raz.

### Mutacja

**Mutacja** wprowadza drobną losową zmianę, która nie pochodzi od żadnego rodzica. U nas z prawdopodobieństwem `mutation_rate` dziecko dostaje odwrócenie losowego fragmentu, czyli ruch 2-opt z lekcji 4.1. W `task.py` jest gotowa funkcja `reverse_segment`. Mutacja zmienia tylko nowe dziecko, nigdy trasy, które już są w populacji.

### Elityzm

**Elityzm** kopiuje najlepszego osobnika do następnego pokolenia bez zmian. Bez niego najlepsza trasa może zginąć, bo selekcja jest losowa, a dzieci bywają gorsze od rodziców. Z elityzmem najlepsza długość w populacji nigdy nie rośnie.

### Pseudokod

```text
function GENETIC-ALGORITHM(problem, size, generations, rng, mutation_rate, k)
    population ← size random tours
    history ← [the best length in population]
    repeat generations times
        children ← [the best tour of population]                 ▷ elitism
        while |children| < size do
            a ← TOURNAMENT(population, k contestants drawn with rng)
            b ← TOURNAMENT(population, k contestants drawn with rng)
            child ← OX(a, b, i, j) for random cut points i < j
            with probability mutation_rate: reverse a random segment of child
            append child to children
        population ← children
        append the best length in population to history
    return the best tour of population, history
```

Algorytm zwraca najlepszą trasę ostatniej populacji i historię: listę najlepszych długości w każdym pokoleniu, od populacji początkowej do ostatniej.

### Różnorodność i przedwczesna zbieżność

Krzyżowanie potrafi połączyć dobre fragmenty tylko wtedy, gdy rodzice się różnią. Gdy selekcja jest silna, a mutacja rzadka, w kilkadziesiąt pokoleń populacja wypełnia się kopiami kilku tras. To **przedwczesna zbieżność**: krzyżowanie dwóch takich samych tras daje tę samą trasę, więc dalej działa już tylko mutacja. W eksperymencie 3 przy mutacji 0,05 z 60 różnych tras po 50 pokoleniach zostaje 9.

To znów kompromis między eksploracją a eksploatacją. Silna selekcja i elityzm eksploatują to, co już jest dobre, a mutacja i różnorodność populacji eksplorują. Rolę temperatury z wyżarzania pełnią tu wielkość turnieju i prawdopodobieństwo mutacji.

### Ograniczenia

- **Brak gwarancji.** Jak przeszukiwanie lokalne, algorytm genetyczny nie wie, czy znalazł optimum.
- **Wiele parametrów.** Wielkość populacji, liczba pokoleń, prawdopodobieństwo mutacji, wielkość turnieju: każdy wpływa na wynik, a dobre wartości zależą od problemu.
- **Operatory zależą od kodowania.** Dla permutacji potrzebne są specjalne operatory, takie jak OX. Złe operatory tworzą niepoprawne rozwiązania albo niszczą to, co rodzice mieli dobrego.
- **Na trasach sam GA jest słaby.** Krzyżowanie i losowa mutacja rzadko trafiają w poprawę, a każde dziecko kosztuje jedną ocenę trasy. W eksperymencie 4, na zamówieniu z 40 polami i przy tym samym budżecie 20 000 ocen, wyżarzanie znajduje trasy o długości 200–204, a algorytm genetyczny 342–398. W praktyce łączy się GA z przeszukiwaniem lokalnym: to **algorytm memetyczny**, który sprawdzisz w ostatniej komórce notebooka.

## Prześledź ręcznie

### Przykład rozwiązany

Krzyżowanie porządkowe dla rodziców z 8 przystankami i punktów cięcia *i* = 3, *j* = 5. Pogrubiony jest fragment pierwszego rodzica, który dziecko zachowuje:

<!-- generated:ga-table example=ox_worked lang=pl -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Rodzic 1 | 1 | 2 | 3 | **4** | **5** | **6** | 7 | 8 |
| Rodzic 2 | 8 | 6 | 4 | 2 | 7 | 5 | 3 | 1 |
| Dziecko | 8 | 2 | 7 | **4** | **5** | **6** | 3 | 1 |

1. Dziecko zachowuje odcinek rodzica 1 na pozycjach 3…5: [4, 5, 6].
2. Geny rodzica 2 od pozycji 6, z zawinięciem na początek: [3, 1, 8, 6, 4, 2, 7, 5].
3. Bez genów z odcinka: [3, 1, 8, 2, 7].
4. Wypełniają po kolei pozycje 6, 7, 0, 1, 2.
<!-- /generated -->

Sprawdzenie: dziecko ma każdy przystanek dokładnie raz. Przystanki spoza fragmentu (3, 1, 8, 2, 7) występują w nim w tej samej kolejności co w drugim rodzicu, licząc od pozycji 6.

### Twoja kolej

**Krzyżowanie.** Wykonaj krzyżowanie porządkowe dla rodziców:

<!-- generated:ga-table example=ox_exercise lang=pl show=inputs -->
| | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|---|
| Rodzic 1 | 3 | 7 | 1 | 8 | 2 | 6 | 4 | 5 |
| Rodzic 2 | 6 | 1 | 5 | 2 | 8 | 4 | 7 | 3 |

Punkty cięcia: i = 2, j = 4.
<!-- /generated -->

Wpisz w `CROSSOVER_CHILDREN` dwoje dzieci: OX(rodzic 1, rodzic 2) i OX(rodzic 2, rodzic 1), oba z tymi samymi punktami cięcia.

**Turnieje.** Populacja ma sześć tras o długościach:

<!-- generated:ga-table example=tournament_exercise lang=pl show=inputs -->
| Osobnik | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Długość trasy | 58 | 44 | 61 | 44 | 70 | 52 |

Turnieje: [0, 2, 5], [4, 3, 1], [2, 4].
<!-- /generated -->

Każdy turniej to lista indeksów wylosowanych zawodników. Wpisz w `TOURNAMENT_WINNERS` indeks zwycięzcy każdego turnieju.

**Ruletka.** Populacja ma cztery trasy o długościach:

<!-- generated:ga-table example=roulette_exercise lang=pl show=inputs -->
| Osobnik | 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| Długość trasy | 20 | 25 | 40 | 50 |
<!-- /generated -->

Przystosowanie trasy to 1/*L*. Wpisz w `ROULETTE` prawdopodobieństwo, że ruletka wybierze każdą z nich, z dokładnością do czterech miejsc po przecinku.

## Własności

| | Algorytm genetyczny |
|---|---|
| Pokolenie | tyle ocen tras, ile osobników w populacji |
| Pamięć | cała populacja |
| Koniec | po zadanej liczbie pokoleń |
| Optymalność | nie |
| Losowość | tak; wynik zależy od ziarna |
| Najlepsza długość w kolejnych pokoleniach | z elityzmem nigdy nie rośnie |

W wersji wzorcowej populacja 60 tras przez 150 pokoleń na zamówieniu z 12 polami to około 0,04 s.

## Częste błędy

1. **Krzyżowanie jednopunktowe na trasach.** Sklejenie początku jednego rodzica z końcem drugiego daje listę, w której jedne przystanki się powtarzają, a innych brakuje. To nie jest trasa, a `problem.tour_length` zgłasza błąd.
2. **Wypełnianie od początku.** Wolne pozycje dziecka są wypełniane od pozycji 0 genami drugiego rodzica od jego początku. Powstaje poprawna permutacja, ale to inny operator niż OX.
3. **Rodzic zmieniony w miejscu.** Dziecko powstaje w liście pierwszego rodzica. Rodzic w populacji zamienia się w dziecko, choć jego długość została zmierzona wcześniej.
4. **Przystosowanie odwrócone.** Turniej wybiera najdłuższą trasę. Rodzicami zostają najgorsze trasy, a elityzm chroni tylko najlepszą trasę, jaką populacja już ma.
5. **Odwrócona reguła remisów.** Porównanie `<=` sprawia, że z dwóch tras tej samej długości wygrywa ta, która stoi na liście zawodników dalej.
6. **Zapomniany elityzm.** Najlepsza trasa nie przechodzi do następnego pokolenia. Najlepsza długość potrafi wtedy wzrosnąć z pokolenia na pokolenie.
7. **Mutacja rodzica zamiast dziecka.** Odwrócenie fragmentu zmienia trasę wybraną w turnieju, czyli trasę, która wciąż jest w populacji, często elitę. Zapisane długości przestają pasować do tras.
8. **Losowość z modułu `random`.** Punkty cięcia, zawodnicy albo mutacja są losowane funkcjami modułu `random` zamiast metodami `rng`. Uruchomienie z tym samym ziarnem daje wtedy za każdym razem co innego.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: krzyżowanie i selekcja ręcznie

Wypełnij w `task.py` stałe `CROSSOVER_CHILDREN`, `TOURNAMENT_WINNERS` i `ROULETTE` według sekcji „Twoja kolej”. Prawdopodobieństwa test przyjmuje z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje:

- `order_crossover(p1, p2, i, j)`: dziecko według OX; rodzice się nie zmieniają;
- `tournament(population, lengths, contestants)`: najkrótsza z tras zawodników, a przy remisie trasa tego, który jest pierwszy na liście `contestants`;
- `genetic_algorithm(problem, population_size, generations, rng, mutation_rate, tournament_size)`: algorytm według pseudokodu, zwraca parę (najlepsza trasa ostatniej populacji, historia).

Populację początkową twórz przez `problem.random_tour(rng)`, a trasy mierz wyłącznie przez `problem.tour_length(tour)`. Po utworzeniu nowej populacji zmierz każdą jej trasę, także elitę: jedno pokolenie to tyle ocen tras, ile osobników, jak w tabeli własności. Każdy losowy wybór rób przez `rng`, dla każdego dziecka w tej kolejności:

1. `rng.sample(range(population_size), tournament_size)`: zawodnicy pierwszego turnieju, potem tak samo drugiego;
2. `sorted(rng.sample(range(n), 2))`, gdzie *n* = `problem.n`: punkty cięcia, dwa różne, więc *i* < *j*;
3. `rng.random()`: decyzja o mutacji;
4. jeśli mutacja zachodzi, drugie `sorted(rng.sample(range(n), 2))`: odcinek, który odwraca gotowa funkcja `reverse_segment`.

Testy nie sprawdzają kolejności losowań, ale przy tej kolejności liczby w notebooku zgadzają się z liczbami w tej lekcji.

Testy sprawdzają krzyżowanie i turniej dokładnie. Cały algorytm sprawdzają na stałych ziarnach: najlepsza długość nie może rosnąć z pokolenia na pokolenie, a na zamówieniu z 12 polami (populacja 60, 150 pokoleń, mutacja 0,5) trasa ma być nie dłuższa niż 130, czyli 5% powyżej optimum 124, w co najmniej 8 ziarnach na 10.

`task.py` nie importuje `introai.optimize.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/02_genetic_algorithms
```

Zacznij od `order_crossover` i `tournament`. Testy całego algorytmu mają sens dopiero wtedy, gdy obie funkcje przechodzą.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Jakości na dużych zamówieniach.** Testy sprawdzają zamówienie z 12 polami. Na 40 polach algorytm genetyczny bez przeszukiwania lokalnego wypada słabo, nawet napisany bezbłędnie.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Doboru parametrów.** Testy podają parametry. Jak je dobierać, pokazują eksperymenty.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego algorytm przegrywa z wyżarzaniem.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.optimize.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jaka część dzieci z krzyżowania jednopunktowego nie jest trasą?
2. Jak wielkość populacji i prawdopodobieństwo mutacji wpływają na wynik przy stałym budżecie?
3. Jak zmienia się różnorodność populacji przy rzadkiej i częstej mutacji?
4. Jak algorytm genetyczny wypada w porównaniu z wyżarzaniem przy tym samym budżecie?
5. Twoja kolej: co daje połączenie algorytmu genetycznego z przeszukiwaniem lokalnym?

## Pytania kontrolne

1. Dlaczego krzyżowanie jednopunktowe działa w problemie 8 hetmanów zakodowanym jako ciąg cyfr, a nie działa dla tras? Co by się stało z hetmanami, gdyby kodować je permutacją?
2. Po co elityzm? Co pokazałaby historia najlepszych długości bez niego?
3. Selekcja turniejowa z dużym *k* i mała mutacja szybko dają dobre trasy, ale często nie najlepsze. Dlaczego?
4. Przy tym samym budżecie 20 000 ocen wyżarzanie znalazło trasy dużo krótsze niż algorytm genetyczny. Wyjaśnij dlaczego. Czy z tego wynika, że algorytm genetyczny jest gorszą metodą?
5. Algorytm memetyczny z notebooka znalazł trasę o długości 200 we wszystkich pięciu ziarnach. Czy to dowód, że jest lepszy od wyżarzania? Czego brakuje do uczciwego porównania?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: krzyżowanie porządkowe</summary>

Zacznij od listy `[None] * n` i wpisz fragment `p1[i : j + 1]` na pozycje *i*…*j*. Potem zbuduj listę genów `p2[j + 1 :] + p2[: j + 1]` bez tych, które już są w dziecku. Pozostaje wpisać je po kolei na pozycje `(j + 1 + k) % n` dla *k* = 0, 1, …

</details>

<details>
<summary>Podpowiedź 2: historia</summary>

Po utworzeniu populacji zmierz wszystkie trasy i dopisz najmniejszą długość do historii. Zrób to samo po każdym pokoleniu. Z *G* pokoleniami historia ma *G* + 1 wartości. Elitę wybierz jako trasę o najmniejszej długości, przy remisie pierwszą: `lengths.index(min(lengths))`.

</details>

<details>
<summary>Podpowiedź 3: najlepsza długość rośnie albo nie pasuje do trasy</summary>

Sprawdź, czy elita trafia do nowej populacji przed pozostałymi dziećmi i czy nic jej potem nie zmienia. `reverse_segment` zwraca nową listę: przypisz wynik do dziecka, a nie zmieniaj rodzica. Jeśli wyniki różnią się między uruchomieniami z tym samym ziarnem, gdzieś korzystasz z modułu `random` zamiast z `rng`.

</details>

## Co zapamiętać

- Algorytm genetyczny utrzymuje populację rozwiązań: selekcja wybiera rodziców, krzyżowanie łączy ich cechy, mutacja dodaje nowe, a elityzm chroni najlepsze.
- Kodowanie decyduje o operatorach. Dla tras jako permutacji potrzebne jest krzyżowanie, które zachowuje permutację, na przykład OX.
- Różnorodność populacji jest zasobem. Zbyt silna selekcja i zbyt rzadka mutacja prowadzą do przedwczesnej zbieżności.
- „Inspirowany naturą” nie znaczy „lepszy”. Na trasach sam algorytm genetyczny przegrywa z wyżarzaniem przy tym samym budżecie, a dobrze działa dopiero połączony z przeszukiwaniem lokalnym.
- Metody losowe porównuje się na tym samym problemie, przy tym samym budżecie i na wielu ziarnach.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/02_genetic_algorithms/](../../../solutions/04_nature_inspired/02_genetic_algorithms/).
- Lekcja 4.3 też rozwija populację, ale inaczej: mrówki budują trasy krok po kroku i zostawiają ślad feromonowy. Na końcu porównasz wszystkie metody modułu.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 4.1.4 (algorytmy ewolucyjne).
- J. H. Holland, *Adaptation in Natural and Artificial Systems*, University of Michigan Press, 1975.
- D. E. Goldberg, *Genetic Algorithms in Search, Optimization, and Machine Learning*, Addison-Wesley, 1989.
- L. Davis, *Applying adaptive algorithms to epistatic domains*, w: *Proceedings of the 9th International Joint Conference on Artificial Intelligence*, 1985, s. 162–164.
- P. Moscato, *On evolution, search, optimization, genetic algorithms and martial arts: towards memetic algorithms*, Caltech Concurrent Computation Program, C3P Report 826, 1989.
