[English](README.md) | **Polski**

# Lekcja 4.4 — Optymalizacja rojem cząstek (PSO)

**Opcjonalna** · Wymagania: 4.3 Optymalizacja mrowiskowa (ACO) (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odróżnisz optymalizację ciągłą od kombinatorycznej z lekcji 4.1–4.3;
- opiszesz rój cząstek: pozycję, prędkość, najlepszą pozycję cząstki i najlepszą pozycję roju;
- policzysz ręcznie jeden krok cząstki, razem z przycięciem do granic;
- zaimplementujesz PSO i użyjesz go do rozmieszczenia stacji ładowania na hali;
- wyjaśnisz, jak bezwładność reguluje kompromis między eksploracją a eksploatacją.

## Problem

Na hali magazynu pracuje 60 stanowisk, do których jeżdżą roboty. Chcemy postawić trzy stacje ładowania tak, żeby robot z każdego stanowiska miał jak najbliżej do najbliższej stacji. Stacja może stanąć w dowolnym punkcie hali, nie tylko na polu siatki.

Tu kończą się metody z lekcji 4.1–4.3. Trasa miała skończenie wiele sąsiadów: ruchów 2-opt było *n*(*n* − 1)/2. Pozycji stacji jest nieskończenie wiele, a „sąsiad” punktu (5,0; 3,0) to równie dobrze (5,1; 3,0), jak (5,0001; 3,0). Potrzebujemy metody dla **optymalizacji ciągłej**, w której rozwiązanie to wektor liczb rzeczywistych.

Upraszczamy jedną rzecz: odległość liczymy w linii prostej i pomijamy regały. To założenie pasuje do otwartej hali; w hali z alejkami trzeba by liczyć drogę jak w lekcji 4.1.

## Intuicja

Wyobraź sobie stado ptaków, które szuka pożywienia. Każdy ptak pamięta, gdzie sam znalazł najwięcej, i widzi, gdzie najwięcej znalazło całe stado. Leci dalej trochę tam, gdzie leciał, trochę w stronę swojego najlepszego miejsca, a trochę w stronę najlepszego miejsca stada. Z czasem stado zbiera się tam, gdzie jedzenia jest najwięcej.

Optymalizacja rojem cząstek (*particle swarm optimization*, PSO) zapisuje ten pomysł wzorem. Cząstka to punkt w przestrzeni rozwiązań, który ma prędkość. W każdej iteracji prędkość zmienia się pod wpływem trzech sił: bezwładności, pamięci cząstki i informacji od roju.

## Model formalny i pseudokod

### Pozycja, prędkość i dwie pamięci

Rozwiązanie to wektor *x* = (*x*<sub>1</sub>, …, *x*<sub>*n*</sub>), a każda współrzędna ma swoje granice [*l*<sub>*d*</sub>, *u*<sub>*d*</sub>]. Funkcja kosztu *f*(*x*) mówi, jak dobre jest rozwiązanie; szukamy jej minimum. W zadaniu z lekcji *x* = (*x*<sub>1</sub>, *y*<sub>1</sub>, *x*<sub>2</sub>, *y*<sub>2</sub>, *x*<sub>3</sub>, *y*<sub>3</sub>) to współrzędne trzech stacji, a *f* to średnia odległość stanowiska od najbliższej stacji.

Każda cząstka *i* ma:

- **pozycję** *x*<sub>*i*</sub>, czyli rozwiązanie, które teraz sprawdza;
- **prędkość** *v*<sub>*i*</sub>, czyli wektor przesunięcia w jednej iteracji;
- **własną najlepszą pozycję** *p*<sub>*i*</sub>, najlepszą, w jakiej kiedykolwiek była.

Rój pamięta **najlepszą pozycję roju** *g*, najlepszą, w jakiej była którakolwiek cząstka.

### Krok cząstki

W każdym wymiarze *d* cząstka losuje dwie liczby *r*<sub>1</sub>, *r*<sub>2</sub> z przedziału [0, 1) i liczy nową prędkość:

*v* ← *w* · *v* + *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*) + *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*).

Trzy składniki to:

- **bezwładność** *w* · *v*: cząstka leci dalej w tę stronę, w którą leciała;
- **pamięć** *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*): przyciąga ją jej własna najlepsza pozycja;
- **informacja od roju** *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*): przyciąga ją najlepsza pozycja roju.

Liczby losowe sprawiają, że każda cząstka i każdy wymiar dostają inną mieszankę obu przyciągań. Potem cząstka się przesuwa: *x* ← *x* + *v*. Jeśli wyjdzie poza granice, przycinamy pozycję do granicy: stacja nie może stanąć za ścianą hali. Prędkości przy przycięciu nie zmieniamy.

### Parametry

Używamy wartości, które Clerc i Kennedy wyprowadzili z analizy stabilności roju: *w* = 0,7298 i *c*<sub>1</sub> = *c*<sub>2</sub> = 1,49618. Przy tych wartościach cząstki ani nie rozlatują się w nieskończoność, ani nie zatrzymują zbyt szybko. Rój ma 30 cząstek, a prędkości na starcie wynoszą 0.

### Pseudokod

```text
function PSO(problem, particles, iterations, rng, w, c1, c2) returns a position
    for each particle i do
        x_i ← a position drawn with rng.uniform(l_d, u_d) in each dimension d
        v_i ← 0;  p_i ← x_i;  f_i ← COST(x_i)
    g ← the p_i with the smallest f_i;  f_g ← that cost
    history ← [f_g]
    repeat iterations times
        for each particle i do
            r1, r2 ← one rng.random() per dimension each
            v_i ← w·v_i + c1·r1·(p_i − x_i) + c2·r2·(g − x_i)      ▷ dimension by dimension
            x_i ← x_i + v_i, clipped to the bounds
            c ← COST(x_i)                                         ▷ one measurement per move
            if c < f_i then p_i ← x_i;  f_i ← c
                if c < f_g then g ← x_i;  f_g ← c
        append f_g to history
    return g, history
```

Najlepsza pozycja roju zmienia się od razu, gdy któraś cząstka ją poprawi, a nie dopiero po ruchu wszystkich. To wersja **asynchroniczna**, najczęstsza w podręcznikach. Historia zawiera najlepszy koszt roju po każdej iteracji, a `history[0]` to najlepszy koszt roju startowego.

### Funkcja Rastrigina

Klasycznym testem metod ciągłych jest funkcja Rastrigina:

*f*(*x*) = 10*n* + Σ<sub>*d*</sub> (*x*<sub>*d*</sub><sup>2</sup> − 10 cos(2π*x*<sub>*d*</sub>)),  *x*<sub>*d*</sub> ∈ [−5,12; 5,12].

Jej minimum globalne to 0 w punkcie (0, …, 0). Człon z cosinusem tworzy jednak regularną siatkę minimów lokalnych, mniej więcej w każdym punkcie o współrzędnych całkowitych. W dwóch wymiarach jest ich ponad sto, a w dziesięciu około 11<sup>10</sup>. Metoda, która schodzi tylko w dół, utknie w pierwszym z nich.

### Eksploracja i eksploatacja

Bezwładność *w* odgrywa tu rolę temperatury z wyżarzania. Duże *w* pozwala cząstkom długo lecieć i oglądać dalekie obszary, czyli eksplorować. Małe *w* szybko je hamuje, więc rój skupia się wokół najlepszych znanych pozycji, czyli eksploatuje. Przy *w* ≥ 1 prędkości rosną bez końca i rój się rozlatuje. W eksperymencie 4 *w* = 0,9 długo nie pozwala cząstkom się ustabilizować, a *w* = 0,4 sprawia, że rój zbiera się za szybko i częściej utyka.

### Ograniczenia

- **Brak gwarancji.** Rój może utknąć w optimum lokalnym. W naszym zadaniu najlepszy znany układ ma średnią odległość 2,38 m, ale w części ziaren rój kończy na 2,453 m: dwa skupiska stanowisk dzielą jedną stację.
- **Wymiar.** Im więcej wymiarów, tym trudniej. Na funkcji Rastrigina w 10 wymiarach rój jest wielokrotnie lepszy od losowania, ale do 0 nie dochodzi.
- **Parametry.** *w*, *c*<sub>1</sub>, *c*<sub>2</sub> i liczba cząstek wpływają na wynik. Wartości z literatury są dobrym początkiem, nie gwarancją.
- **Tylko problemy ciągłe.** PSO w tej postaci nie umie szukać tras ani planów, bo nie ma w nich sensu „przesunięcie o wektor”.

## Prześledź ręcznie

### Przykład rozwiązany

Jedna cząstka w dwóch wymiarach, na hali 20 × 12:

<!-- generated:pso-table example=pso_worked lang=pl -->
w = 0,7, c1 = 1, c2 = 2. Granice: pierwsza współrzędna od 0 do 20, druga od 0 do 12.

| Wymiar | x | v | p | g | r1 | r2 | w·v | c1·r1·(p − x) | c2·r2·(g − x) | nowe v | nowe x |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 3 | 0,5 | 4 | 6 | 0,5 | 0,1 | 0,35 | 0,5 | 0,6 | 1,45 | 4,45 |
| 2 | 5 | −1 | 4 | 7 | 0,25 | 0,4 | −0,7 | −0,25 | 1,6 | 0,65 | 5,65 |
<!-- /generated -->

W pierwszym wymiarze wszystkie trzy składniki są dodatnie: cząstka już leciała w prawo, a obie najlepsze pozycje leżą na prawo od niej. W drugim bezwładność ciągnie w dół, własna najlepsza pozycja też trochę w dół, a najlepsza pozycja roju mocno w górę i to ona wygrywa.

### Twoja kolej

Cząstka blisko górnej ściany hali:

<!-- generated:pso-table example=pso_exercise lang=pl show=inputs -->
w = 0,5, c1 = 1,5, c2 = 1,5. Granice: pierwsza współrzędna od 0 do 20, druga od 0 do 12.

| Wymiar | x | v | p | g | r1 | r2 |
|---|---|---|---|---|---|---|
| 1 | 4 | 1 | 5 | 8 | 0,4 | 0,2 |
| 2 | 11 | 2 | 12 | 12 | 0,5 | 0,6 |
<!-- /generated -->

Policz nową prędkość i nową pozycję (po przycięciu do granic). Wpisz je w `VELOCITY_AFTER` i `POSITION_AFTER`.

## Własności

| | PSO |
|---|---|
| Iteracja | jeden pomiar kosztu na cząstkę |
| Pamięć | pozycja, prędkość i najlepsza pozycja każdej cząstki |
| Koniec | po zadanej liczbie iteracji |
| Optymalność | nie |
| Wymagania wobec funkcji | tylko wartości; pochodne nie są potrzebne |
| Najlepszy koszt w historii | nigdy nie rośnie |

W wersji wzorcowej 30 cząstek przez 200 iteracji na zadaniu ze stacjami to około 0,14 s.

## Częste błędy

1. **Rój bez bezwładności.** Prędkość liczona jest bez składnika *w* · *v*, więc cząstka w każdej iteracji zaczyna od zera. Rój traci rozpęd: cząstki szybciej się zbierają i łatwiej utykają.
2. **Zamienione przyciągania.** *c*<sub>1</sub> · *r*<sub>1</sub> mnoży (*g* − *x*), a *c*<sub>2</sub> · *r*<sub>2</sub> mnoży (*p* − *x*). Przy domyślnych parametrach (*c*<sub>1</sub> = *c*<sub>2</sub>) rój zachowuje się tak samo, ale gdy współczynniki się różnią, cząstka słucha mocniej nie tej pamięci, co trzeba.
3. **Cząstki, które opuszczają halę.** Nowa pozycja nie jest przycinana do granic. Stacja może wtedy stanąć poza halą, a koszt liczy się dla punktu, którego nie ma.
4. **Rój z krótką pamięcią.** Najlepsza pozycja roju to najlepsza z obecnych pozycji, a nie najlepsza w historii. Gdy wszystkie cząstki odlecą z dobrego miejsca, rój o nim zapomina, a najlepszy koszt w historii może wzrosnąć.
5. **Cząstka bez pamięci.** Własna najlepsza pozycja cząstki nie jest aktualizowana i zostaje pozycją startową. Cząstki ciągnie wtedy ciągle do przypadkowych punktów startowych.
6. **Ta sama pozycja mierzona dwa razy.** Nowa pozycja jest mierzona raz, żeby sprawdzić, czy jest lepsza, i drugi raz, żeby zapamiętać koszt. Wynik jest ten sam, ale każdy ruch zużywa dwa pomiary, więc budżet przestaje się zgadzać, a w notebooku pomiary nie układają się już po 30 na iterację.
7. **Jedna liczba losowa na wszystkie wymiary.** *r*<sub>1</sub> i *r*<sub>2</sub> są losowane raz na cząstkę, a nie osobno w każdym wymiarze. Cząstka porusza się wtedy tylko wzdłuż prostych w stronę *p* i *g* i gorzej bada otoczenie.
8. **Losowość z modułu `random`.** *r*<sub>1</sub> i *r*<sub>2</sub> są losowane funkcją `random.random` zamiast metodą `rng.random`. Uruchomienie z tym samym ziarnem daje wtedy za każdym razem co innego.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: jeden krok ręcznie

Wypełnij w `task.py` listy `VELOCITY_AFTER` i `POSITION_AFTER` według sekcji „Twoja kolej”. Test przyjmuje wartości z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje:

- `update_velocity(v, x, p, g, r1, r2, w, c1, c2)`: nowa prędkość według wzoru, wymiar po wymiarze; argumenty się nie zmieniają;
- `move(x, v, bounds)`: nowa pozycja *x* + *v* przycięta do granic `bounds`, czyli listy par (*l*, *u*);
- `pso(problem, particles, iterations, rng, w, c1, c2)`: rój według pseudokodu, zwraca parę (najlepsza pozycja roju, historia).

Koszt pozycji mierz wyłącznie przez `problem.cost(x)`, raz na każdy ruch cząstki. Na starcie zmierz wszystkie cząstki, zanim zaczniesz pierwszą iterację. Granice są w `problem.bounds`, a liczba wymiarów w `problem.dim`. Każdy losowy wybór rób przez `rng`: `rng.uniform(l, u)` na starcie, `rng.random()` dla *r*<sub>1</sub> i *r*<sub>2</sub>.

Testy sprawdzają krok cząstki dokładnie. Cały rój sprawdzają na stałych ziarnach:

- żadna zmierzona pozycja nie wychodzi poza granice;
- każda nowa pozycja jest mierzona raz, a *r*<sub>1</sub> i *r*<sub>2</sub> są losowane osobno w każdym wymiarze;
- najlepszy koszt w historii nie rośnie;
- funkcja Rastrigina w 2 wymiarach spada poniżej 0,01 w co najmniej 8 ziarnach na 10;
- stacje są rozmieszczone ze średnią odległością co najwyżej 2,46 m w co najmniej 8 ziarnach na 10.

`task.py` nie importuje `introai.optimize.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/04_nature_inspired/04_particle_swarm
```

Zacznij od `update_velocity` i `move`, potem `pso`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Kolejności losowań.** Testy przyjmują dowolną kolejność, o ile wszystkie liczby pochodzą z `rng`.
- **Zachowania prędkości przy ścianie.** Pseudokod nie zmienia prędkości przy przycięciu. Wersja, która ją wtedy zeruje, też przechodzi testy.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego rój utknął w gorszym układzie stacji.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.optimize.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak rój zbiera się w minimum funkcji Rastrigina w dwóch wymiarach?
2. Jak rój wypada przy przeszukiwaniu losowym w 2 i w 10 wymiarach?
3. Jakie układy stacji znajduje rój w 20 ziarnach?
4. Jak bezwładność *w* wpływa na wynik?

## Pytania kontrolne

1. Dlaczego do rozmieszczenia stacji nie da się wprost użyć wspinaczki 2-opt z lekcji 4.1?
2. Co dzieje się z cząstką, która jest dokładnie w najlepszej pozycji roju i w swojej własnej najlepszej pozycji? Co ją wtedy porusza?
3. Po co liczby losowe *r*<sub>1</sub> i *r*<sub>2</sub>? Co by się stało, gdyby zawsze wynosiły 0,5?
4. Rój zakończył na układzie stacji 2,453 m zamiast 2,38 m. Co oznacza ten układ na hali i co można zrobić, żeby rój częściej znajdował lepszy?
5. Bezwładność w PSO, temperatura w wyżarzaniu, mutacja w algorytmie genetycznym i parowanie feromonu w ACO: co mają wspólnego?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: krok cząstki</summary>

Prędkość i pozycja to listy, więc wzór stosujesz w pętli po wymiarach `d`: `w * v[d] + c1 * r1[d] * (p[d] - x[d]) + c2 * r2[d] * (g[d] - x[d])`. Przycięcie to `min(u, max(l, wartość))`.

</details>

<details>
<summary>Podpowiedź 2: co pamiętać w pso</summary>

Potrzebujesz list: pozycji, prędkości, najlepszych pozycji cząstek i ich kosztów, a do tego najlepszej pozycji roju i jej kosztu. Gdy zapamiętujesz pozycję jako najlepszą, zapisz jej kopię (`list(x)`), bo pozycja cząstki za chwilę się zmieni.

</details>

<details>
<summary>Podpowiedź 3: rój nie znajduje minimum</summary>

Sprawdź po kolei: czy własne najlepsze pozycje są aktualizowane; czy najlepsza pozycja roju to najlepsza w historii, a nie najlepsza z obecnych; czy prędkość zawiera składnik *w* · *v* i czy jest pamiętana między iteracjami. Jeśli wyniki różnią się między uruchomieniami z tym samym ziarnem, gdzieś korzystasz z modułu `random` zamiast z `rng`.

</details>

## Co zapamiętać

- PSO szuka w przestrzeni ciągłej: cząstki mają pozycje i prędkości, a nie listę sąsiadów.
- Prędkość łączy bezwładność, pamięć cząstki i informację od roju; losowe *r*<sub>1</sub> i *r*<sub>2</sub> mieszają je inaczej w każdym kroku.
- Rój pamięta najlepszą pozycję w historii, więc najlepszy koszt nigdy nie rośnie, ale rój może utknąć w optimum lokalnym.
- Bezwładność reguluje kompromis między eksploracją a eksploatacją, podobnie jak temperatura w wyżarzaniu.
- Z liczbą wymiarów problem robi się szybko trudniejszy, a przeszukiwanie losowe przestaje mieć szanse.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/04_nature_inspired/04_particle_swarm/](../../../solutions/04_nature_inspired/04_particle_swarm/).
- Lekcja 4.5 wraca do harmonogramu dostaw z modułu 3 i układa go algorytmem genetycznym z karą za złamane ograniczenia.
- Lekcja [4.7](../07_metaphor_zoo/README.pl.md) rozbiera „nowy” algorytm, który po przepisaniu okazuje się Twoim PSO.

## Bibliografia

- J. Kennedy, R. Eberhart, *Particle swarm optimization*, w: *Proceedings of ICNN'95 — International Conference on Neural Networks*, t. 4, IEEE, 1995, s. 1942–1948.
- Y. Shi, R. Eberhart, *A modified particle swarm optimizer*, w: *1998 IEEE International Conference on Evolutionary Computation*, IEEE, 1998, s. 69–73.
- M. Clerc, J. Kennedy, *The particle swarm — explosion, stability, and convergence in a multidimensional complex space*, IEEE Transactions on Evolutionary Computation 6(1), 2002, s. 58–73.
