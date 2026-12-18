[English](answers.md) | **Polski**

# Lekcja 8.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/08_reinforcement_learning/01_bandits/README.pl.md).

## Część A

```python
MEAN_AFTER_5 = 0.6
CONSTANT_STEP_AFTER_5 = 0.781

GREEDY_STATION = 1
P_GREEDY = 0.84
P_OTHER = 0.04

UCB_STATION_2 = 2.231
CHOICE_SQRT2 = 2
CHOICE_HALF = 3

REGRET = 1.3
```

### 1. Oszacowania

<!-- generated:estimate-trace example=estimate_exercise lang=pl -->
Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): 1, 0, 0, 1, 1. Stały krok α = 0,5.

Średnia: *Q* ← *Q* + (*r* − *Q*) / *n*. Stały krok: *Q* ← *Q* + α · (*r* − *Q*). Oba oszacowania zaczynają od *Q* = 0.

| Przyjazd *n* | Nagroda *r* | Średnia | Stały krok |
|---|---|---|---|
| 1 | 1 | 1 | 0,5 |
| 2 | 0 | 0,5 | 0,25 |
| 3 | 0 | ≈ 0,3333 | 0,125 |
| 4 | 1 | 0,5 | 0,5625 |
| 5 | 1 | 0,6 | ≈ 0,7813 |
<!-- /generated -->

Średnia to po prostu 3 wolne przyjazdy na 5. Stały krok daje 0,781, więcej niż średnia, bo dwa ostatnie przyjazdy były udane, a stały krok waży ostatnie nagrody najbardziej.

### 2. Wybór ε-zachłanny

<!-- generated:epsilon-table example=epsilon_exercise lang=pl -->
Oszacowania stacji (każda była już odwiedzona), ε = 0,2:

| Stacja | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Oszacowanie | 0,5 | 0,7 | 0,7 | 0,4 | 0,65 |

Stacje 1 i 2 mają równe najwyższe oszacowanie; wybór zachłanny to niższy numer. Zachłanny wybór to stacja 1. Z prawdopodobieństwem 1 − ε = 0,8 robot jedzie do niej, a z prawdopodobieństwem ε = 0,2 losuje jedną z 5 stacji, każdą z szansą ε / 5 = 0,04, także stację 1.

| Stacja | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Prawdopodobieństwo wyboru | 0,04 | 0,8 + ε / 5 = 0,84 | 0,04 | 0,04 | 0,04 |
<!-- /generated -->

Pułapka to remis stacji 1 i 2. Stacja 2 ma takie samo oszacowanie jak stacja 1, ale wybór zachłanny to niższy numer, więc stacja 2 dostaje tylko ε/5 = 0,04, tak jak stacje gorsze.

### 3. UCB1

<!-- generated:ucb-table example=ucb_exercise lang=pl -->
Po *t* = 20 ładowaniach, ln *t* ≈ 2,9957:

| Stacja | Przyjazdy *n* | Oszacowanie *Q* |
|---|---|---|
| 0 | 8 | 0,625 |
| 1 | 6 | 0,5 |
| 2 | 2 | 0,5 |
| 3 | 4 | 0,75 |

| Stacja | Premia, *c* = √2 | UCB1, *c* = √2 | Premia, *c* = 0,5 | UCB1, *c* = 0,5 |
|---|---|---|---|---|
| 0 | ≈ 0,8654 | ≈ 1,4904 | ≈ 0,306 | ≈ 0,931 |
| 1 | ≈ 0,9993 | ≈ 1,4993 | ≈ 0,3533 | ≈ 0,8533 |
| 2 | ≈ 1,7308 | ≈ 2,2308 | ≈ 0,6119 | ≈ 1,1119 |
| 3 | ≈ 1,2239 | ≈ 1,9739 | ≈ 0,4327 | ≈ 1,1827 |

Premia to *c* · √(ln *t* / *n*), a UCB1 to *Q* + premia. Przy *c* = √2 robot wybiera stację 2, a przy *c* = 0,5 stację 3.
<!-- /generated -->

Przy *c* = √2 premia stacji 2, odwiedzonej tylko 2 razy, przeważa nad wszystkim innym. Przy *c* = 0,5 premie są małe i wygrywa stacja 3 z najwyższym oszacowaniem 0,75, choć stacja 2 nadal ma największą premię.

### 4. Żal

<!-- generated:regret-table example=regret_exercise lang=pl -->
| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo, że jest wolna | 0,5 | 0,8 | 0,6 |

Kolejne wybory robota: 0, 1, 2, 2, 1, 2, 2, 2.

Najlepsza jest stacja 1 (0,8). Żal jednego ładowania to 0,8 minus prawdopodobieństwo wybranej stacji.

| Ładowanie | Stacja | Żal | Łączny żal |
|---|---|---|---|
| 1 | 0 | 0,8 − 0,5 = 0,3 | 0,3 |
| 2 | 1 | 0 | 0,3 |
| 3 | 2 | 0,8 − 0,6 = 0,2 | 0,5 |
| 4 | 2 | 0,8 − 0,6 = 0,2 | 0,7 |
| 5 | 1 | 0 | 0,7 |
| 6 | 2 | 0,8 − 0,6 = 0,2 | 0,9 |
| 7 | 2 | 0,8 − 0,6 = 0,2 | 1,1 |
| 8 | 2 | 0,8 − 0,6 = 0,2 | 1,3 |

Po 8 ładowaniach łączny żal wynosi 1,3: tyle wolnych przyjazdów robot stracił średnio przez to, że nie zawsze wybierał najlepszą stację.
<!-- /generated -->

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `epsilon_greedy` i `ucb1` korzystają z dwóch funkcji pomocniczych: `first_unvisited` zwraca pierwszą stację z licznikiem 0, a `best` szuka największej wartości pętlą, która zmienia kandydata tylko przy wartości ściśle większej, więc przy remisie zostaje niższy numer. `run_bandit` zwiększa licznik przed aktualizacją, bo `count` obejmuje nową nagrodę.

Alternatywy:

- [ucb1_with_max_key.py](alternatives/ucb1_with_max_key.py) szuka najlepszej stacji funkcją `max` z kluczem. `max` zwraca pierwszy z równych elementów, więc reguła remisu się nie zmienia;
- [epsilon_greedy_draws_both.py](alternatives/epsilon_greedy_draws_both.py) losuje przy każdym wywołaniu i liczbę, i stację. Losuje w innej kolejności niż wersja wzorcowa, więc przy tym samym ziarnie wybiera inne stacje, ale każdą z właściwym prawdopodobieństwem.

## Pytania kontrolne

### 1. Dlaczego zachłanny robot utyka

Zachłanny robot opiera każdą decyzję na oszacowaniach z kilku przyjazdów. Jeśli najlepsza stacja przy pierwszym przyjeździe była zajęta, a jakaś gorsza wolna, gorsza ma wyższe oszacowanie i robot jedzie do niej. Jej średnia nie spadnie do zera, bo stacja bywa wolna, a średnia najlepszej stacji stoi na zerze, bo robot już tam nie wraca i nie ma jak jej poprawić. Błąd się nie koryguje, bo robot zbiera dane tylko o tym, co już wybiera. ε-zachłanny wybór co jakiś czas wysyła robota do losowej stacji, więc pechowa stacja dostaje nowe przyjazdy i jej średnia w końcu rośnie. UCB1 robi to celowo: premia stacji, która długo nie była odwiedzana, rośnie z ln *t*, aż przeważy nad oszacowaniami innych.

Dobra odpowiedź zawiera:

- wyjaśnienie, że gorsze oszacowanie pechowej stacji nigdy się nie poprawia, bo robot nie zbiera o niej nowych danych;
- mechanizm ε-zachłannego wyboru (losowe przyjazdy) i UCB1 (premia rośnie dla rzadko odwiedzanych stacji).

### 2. UCB1 ze stałą √2

Gwarancja logarytmiczna mówi, jak żal rośnie na bardzo długim horyzoncie, a nie, ile wynosi po 1000 ładowaniach. Przy *c* = √2 premia jest duża w porównaniu z różnicami szans stacji (0,1 między dwiema najlepszymi), więc UCB1 przez setki ładowań jeździ do stacji, o których wie już dość dużo. W ponad połowie przebiegów zachłanny robot szybko trafia na najlepszą stację i potem prawie nic nie traci, a w pozostałych traci przy każdym przyjeździe, więc jego średni żal rośnie liniowo. Po 5000 ładowaniach liniowy wzrost wyprzedza logarytmiczny: 329,2 wobec 185,5. Stała *c* ustala, jak bardzo robot ufa swoim oszacowaniom. Mniejsza stała (0,5) daje tu po 1000 ładowaniach żal 25,3. W lekcji 3.8 jej wybór też ma znaczenie: zbyt duże *c* sprawia, że MCTS marnuje symulacje na słabe ruchy, a zbyt małe, że może przeoczyć dobry ruch, który miał pecha w pierwszych symulacjach.

Dobra odpowiedź zawiera:

- rozróżnienie rzędu wzrostu (gwarancja) i stałej (wynik po skończonej liczbie kroków);
- rolę *c* jako równowagi między oszacowaniem a premią, także w MCTS.

### 3. Kolejka przy najlepszej stacji

Po 500 ładowaniach średnia stacji 2 opiera się na kilkuset przyjazdach, z których ok. 75% było udanych. Każdy nowy nieudany przyjazd zmienia ją tylko o (0 − *Q*)/*n*, czyli przy kilkuset przyjazdach o mniej więcej 0,002, więc robot długo jeszcze uważa stację 2 za najlepszą i czeka w kolejce. Stały krok α = 0,1 zmienia oszacowanie o 10% różnicy przy każdym przyjeździe, więc kilka nieudanych przyjazdów wystarcza, żeby spadło poniżej stacji 3. Stały krok byłby gorszy w świecie, który się nie zmienia: oszacowanie skacze po każdym pechowym przyjeździe i nigdy nie uspokaja się tak jak średnia, więc robot częściej przez pomyłkę porzuca najlepszą stację. Eksperyment 4 to pokazuje: bez kolejki łączny żal ze średnią wynosi 43,1, a ze stałym krokiem 64,7.

Dobra odpowiedź zawiera:

- wyjaśnienie, że średnia z wielu przyjazdów reaguje na nowe nagrody coraz słabiej, a stały krok waży ostatnie najbardziej;
- koszt stałego kroku: większy szum w świecie, który się nie zmienia.

### 4. Próbkowanie Thompsona

Przekonanie o stacji to rozkład prawdopodobieństwa jej szansy na wolne miejsce: nie jedna liczba, tylko to, które szanse są prawdopodobne przy dotychczasowych przyjazdach. Na początku każda szansa jest równie możliwa. Po przyjeździe twierdzenie Bayesa przesuwa rozkład w stronę wyższych szans po wolnej stacji i w stronę niższych po zajętej, a z każdym przyjazdem rozkład się zwęża. Robot losuje z każdego przekonania jedną szansę i jedzie do stacji z największą. Stacja mało znana ma szeroki rozkład, więc czasem wylosuje dużą szansę i zostanie sprawdzona. Stacja dobrze znana i zła ma wąski rozkład przy niskich szansach i prawie nigdy nie wygrywa. Ilość eksploracji zależy więc od niepewności, a nie od stałej.

Dobra odpowiedź zawiera:

- przekonanie jako rozkład szansy, aktualizowany twierdzeniem Bayesa i coraz węższy;
- eksplorację jako skutek losowania z szerokich rozkładów niepewnych stacji.

### 5. Kto decyduje o eksploracji

Eksploracja to koszt ponoszony teraz w zamian za wiedzę na później: każde sprawdzenie gorszej stacji to 20 minut stania prawdziwego robota. O tym, ile tego kosztu jest do przyjęcia, powinni decydować ludzie odpowiedzialni za pracę magazynu, np. kierownik zmiany razem z zespołem utrzymania ruchu. Wiedzą oni, ile kosztuje przestój i jak często zmieniają się warunki. Algorytm tego nie wie, a jego parametr (ε albo *c*) tylko tę decyzję zapisuje. Robot mógłby przestać eksplorować, gdy różnice między stacjami są dobrze znane, a warunki stałe. Ryzyko polega na tym, że świat się zmienia, np. przy najlepszej stacji pojawia się kolejka, a robot bez eksploracji tego nie zauważy. Rozsądnym kompromisem jest mała, stała eksploracja albo okresowe przeglądy.

Dobra odpowiedź zawiera:

- eksplorację jako koszt dziś w zamian za wiedzę jutro, o którym decydują ludzie odpowiedzialni za magazyn;
- ryzyko wyłączenia eksploracji w świecie, który się zmienia.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, ε = 0,1, ziarno 1 | ładowania na stacjach 0–4: 23, 104, 802, 46, 25; 289 razy zajęta, 5780 minut czekania; do ok. 150. ładowania robot najczęściej wybiera stację 1 |
| Eksperyment 2, zachłanny robot, 100 przebiegów Twoimi funkcjami | utknął w 41 przebiegach (stacja 3: 25, stacja 1: 11, stacja 0: 4, stacja 4: 1); średni łączny żal 61,2 |
| Eksperyment 2, 1000 przebiegów po 1000 ładowań: żal na ładowanie / najlepsza stacja w ostatnich 100 / utknięte przebiegi | zachłanna 0,066 / 56,7% / 43,3%; ε = 0,01: 0,054 / 65,6% / 34%; ε = 0,1: 0,043 / 83,1% / 9,9%; ε = 0,2: 0,054 / 79,6% / 5,5%; UCB1 √2: 0,080 / 65,9% / 9,4%; UCB1 0,5: 0,024 / 93,5% / 2,4% |
| Eksperyment 3, łączny żal po 1000 / 5000 ładowaniach (300 przebiegów) | zachłanna 68,5 / 329,2; ε = 0,1: 41,2 / 125,8; UCB1 √2: 79,5 / 185,5; UCB1 0,5: 25,3 / 40,1; Thompson 30,1 / 46,5 |
| Eksperyment 4, kolejka po 500 ładowaniach, Twoje funkcje (100 przebiegów) | średnia: żal 96,8, stacja 3 na końcu najczęściej w 73 przebiegach; α = 0,1: żal 65, w 77 przebiegach |
| Eksperyment 4, 1000 przebiegów: łączny żal / stacja 3 w ostatnich 100 | zachłanna 130,2 / 32,6%; ε = 0,1 ze średnią 103,9 / 58,7%; ε = 0,1 z α = 0,1: 67,5 / 59,7% |
| Eksperyment 4, ten sam świat bez kolejki, 1000 przebiegów: łączny żal | ε = 0,1 ze średnią 43,1; ε = 0,1 z α = 0,1: 64,7 |
| Eksperyment 5, 100 przebiegów Twoim `run_bandit`: żal / utknięte | Thompson 27,1 / 0; UCB1 √2: 80,3 / 12; UCB1 0,5: 26 / 2 |
| Eksperyment 6, UCB1 z *c* = 1 | żal 57,1, najlepsza stacja w ostatnich 100: 79%, utknięte 5,3% |
| Czas działania notebooka | ok. 14 s na wersję językową |
