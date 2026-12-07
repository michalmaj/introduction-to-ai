[English](README.md) | **Polski**

# Lekcja 6.4 — Lokalizacja robota filtrem Bayesa

**Opcjonalna** · Wymagania: 6.3 Decyzje przy niepewności (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz położenie robota jako rozkład prawdopodobieństwa na polach korytarza;
- policzysz oba kroki filtru Bayesa: przewidywanie po ruchu i aktualizację po odczycie;
- wyjaśnisz, dlaczego ruch rozmywa przekonanie, a odczyt je wyostrza;
- rozpoznasz sytuację, w której żaden filtr nie ustali położenia;
- sprawdzisz, czy prawdopodobieństwo podawane przez filtr jest skalibrowane;
- zaimplementujesz filtr Bayesa na siatce dla robota jeżdżącego po pętli.

## Problem

Robot transportowy jeździ po zamkniętej pętli korytarza. Korytarz ma 20 pól ponumerowanych od 0 do 19, a po polu 19 jest znowu pole 0. Przy polach 3, 4 i 10 stoją stacje ładowania. Robot nie ma GPS-u. Wie tylko, o ile pól kazał się przesunąć, i ma czujnik, który zauważa stację, gdy przy niej stoi.

Oba źródła wiedzy są zawodne. Koła czasem się ślizgają: robot, który miał przejechać jedno pole, zostaje w miejscu albo przejeżdża dwa. Czujnik czasem nie zauważa stacji albo „widzi” stację, której nie ma. Po restarcie robot nie wie nawet, skąd rusza. Gdzie jest teraz?

Odpowiedzią nie jest jedno pole, tylko rozkład: z jakim prawdopodobieństwem robot jest na każdym polu. Ta lekcja pokazuje, jak uaktualniać ten rozkład po każdym ruchu i każdym odczycie.

Jeśli robiłeś lekcję 1.3: agent z modelem świata ma stan wewnętrzny, który streszcza to, czego agent nie widzi. Przekonanie filtru Bayesa jest takim stanem, tyle że zamiast jednej odpowiedzi trzyma prawdopodobieństwo każdej możliwej odpowiedzi.

## Intuicja

Na początku robot może być wszędzie: każde z 20 pól ma prawdopodobieństwo 1/20. Czujnik zgłasza stację. Stacje są przy trzech polach, więc robot najpewniej stoi przy jednym z nich, choć czujnik czasem się myli. Prawdopodobieństwo skupia się na polach 3, 4 i 10.

Robot przesuwa się o jedno pole. Jeśli był na polu 3, jest teraz na polu 4. Jeśli był na polu 10, jest na polu 11. Całe przekonanie przesuwa się więc o jedno pole do przodu. Koła mogły się jednak poślizgnąć, więc część prawdopodobieństwa zostaje w miejscu, a część przeskakuje o dwa pola. Przekonanie trochę się rozmywa.

Czujnik znowu zgłasza stację. Z podejrzanych miejsc tylko pole 4 ma stację: robot z pola 3 dojechał do stacji na polu 4, a robot z pola 10 dojechał do pustego pola 11. Prawdopodobieństwo skupia się na polu 4. Dwa zawodne źródła razem dały wiedzę, której żadne nie dawało osobno.

## Przekonanie: rozkład na polach

Korytarz ma *n* pól. **Przekonanie** (ang. *belief*) to rozkład

$$bel(i) = P(\text{robot jest na polu } i \mid \text{wszystkie dotychczasowe ruchy i odczyty}),\quad i = 0, \dots, n - 1.$$

Liczby są nieujemne i sumują się do 1. W kodzie przekonanie to lista `belief` długości *n*. Filtr, który trzyma po jednej liczbie dla każdego pola, nazywa się **filtrem histogramowym** albo filtrem na siatce.

Gdy robot nic nie wie, przekonanie jest równomierne: *bel*(*i*) = 1/*n*.

## Krok ruchu: przewidywanie

**Model ruchu** podaje, o ile pól robot naprawdę się przesuwa, gdy kazał sobie przejechać jedno, np. P(krok = 0) = 0,05, P(krok = 1) = 0,9 i P(krok = 2) = 0,05. W kodzie to słownik `{0: 0.05, 1: 0.9, 2: 0.05}`.

Robot z pola *i* trafia na pole (*i* + krok) mod *n*. Na pole *j* może więc trafić z kilku pól, a prawdopodobieństwa tych dróg się sumują:

$$\overline{bel}(j) = \sum_{\text{krok}} P(\text{krok}) \cdot bel\big((j - \text{krok}) \bmod n\big).$$

To prawo prawdopodobieństwa całkowitego: sumujemy po tym, skąd robot przyjechał. Kreska nad *bel* oznacza przekonanie po ruchu, przed odczytem. Ruch nie dodaje wiedzy, więc przekonanie się rozmywa: najwyższy słupek maleje, a sąsiednie rosną. Suma zostaje równa 1.

## Krok czujnika: aktualizacja

**Model czujnika** podaje prawdopodobieństwo odczytu na każdym polu: P(„stacja” | pole ze stacją) = 0,9 i P(„stacja” | pole bez stacji) = 0,05. Dla odczytu „brak stacji” to odpowiednio 0,1 i 0,95. Dla danego odczytu daje to **wiarygodność** (ang. *likelihood*), po jednej liczbie na pole. W kodzie liczy ją pakiet: `corridor.likelihood(seen, sensor)`.

Aktualizacja to twierdzenie Bayesa z lekcji 6.1. Hipotezy to pola, rozkład a priori to przekonanie po ruchu, a obserwacja to odczyt:

$$bel(i) = \frac{P(\text{odczyt} \mid i) \cdot \overline{bel}(i)}{\sum_k P(\text{odczyt} \mid k) \cdot \overline{bel}(k)}.$$

Mnożymy i normalizujemy, dokładnie jak w `posterior` z lekcji 6.1. Odczyt dodaje wiedzę, więc przekonanie zwykle się wyostrza. Gdy wszystkie iloczyny są zerami, odczyt jest przy tym przekonaniu niemożliwy i nie ma czego normalizować.

## Cykl filtru i założenie Markowa

**Filtr Bayesa** powtarza w kółko dwa kroki: ruch i odczyt.

```mermaid
flowchart LR
    B["przekonanie bel"] -->|"ruch: przewidywanie (predict)"| P["przekonanie po ruchu"]
    P -->|"odczyt: aktualizacja (update)"| B
```

Po każdym odczycie przekonanie streszcza całą dotychczasową historię, więc starych odczytów nie trzeba pamiętać. Działa to dzięki dwóm założeniom, które razem nazywa się **założeniem Markowa**:

- położenie po ruchu zależy tylko od obecnego położenia, a nie od tego, jak robot tu dojechał;
- odczyt zależy tylko od obecnego pola.

Gdy założenia nie są prawdziwe, filtr nadal coś liczy, ale jego liczby przestają być dokładne. Na przykład na mokrej podłodze koła ślizgają się w kilku krokach pod rząd, a model ruchu traktuje każdy krok osobno.

### Pseudokod

```
funkcja PREDICT(bel, ruch):
    nowe ← lista n zer
    dla każdego pola i:
        dla każdej pary (krok, p) w ruch:
            nowe[(i + krok) mod n] ← nowe[(i + krok) mod n] + bel[i] · p
    zwróć nowe

funkcja UPDATE(bel, wiarygodność):
    iloczyny ← [bel[i] · wiarygodność[i] dla każdego pola i]
    suma ← suma iloczynów
    jeśli suma = 0: zgłoś błąd (odczyt niemożliwy)
    zwróć [x / suma dla każdego x w iloczynach]

bel ← [1/n, …, 1/n]
po każdym ruchu i odczycie:
    bel ← UPDATE(PREDICT(bel, model ruchu), wiarygodność odczytu)
```

Jeden krok filtru kosztuje O(*n* · *k*) działań dla *n* pól i *k* możliwych przesunięć.

## Kiedy filtr nie może wiedzieć

Weź pętlę 20 pól ze stacjami co 5 pól, przy polach 0, 5, 10 i 15. Każdy odcinek korytarza wygląda tak samo. Robot na polu 2 i robot na polu 7 dostają takie same ciągi odczytów, więc filtr nigdy ich nie odróżni. Przekonanie zostaje rozłożone na cztery jednakowe części, a największe prawdopodobieństwo nie przekracza 1/4 (eksperyment 4). To nie jest błąd filtru. Filtr dobrze opisuje to, czego z takich danych nie da się wiedzieć. Wystarczy przesunąć jedną stację o jedno pole, żeby odcinki między stacjami miały różne długości, i filtr znowu ustala położenie.

Wniosek dla projektu: punkty orientacyjne muszą być rozróżnialne. Liczy się ich układ, a nie sama liczba.

## Skalibrowane przekonanie

Filtr mówi „pole 5 z prawdopodobieństwem 0,85”. Czy w 85% takich sytuacji robot naprawdę stoi na polu 5? Tak, jeśli modele ruchu i czujnika są prawdziwe. Przekonanie jest wtedy **skalibrowane**. W eksperymencie 3 pola wskazane z prawdopodobieństwem od 0,8 do 0,9 (średnio 0,84) były prawdziwe w 85% kroków. Filtr, który zbyt mocno ufa czujnikowi (zakłada 0,99 i 0,01 zamiast 0,9 i 0,05), szybciej ogłasza pewność: przekracza 0,8 średnio po 10 krokach zamiast po 15, ale myli się wtedy w 25% przejazdów zamiast w 12%. Jego „0,85” oznacza trafienie tylko w 75% kroków. Pewność filtru jest warta tyle, ile modele, z których ją liczy.

## Ograniczenia

- **Rozmiar siatki.** Filtr trzyma liczbę dla każdego pola. Na pętli 20 pól to nic, ale hala 100 m × 100 m podzielona na kwadraty 10 cm × 10 cm ma milion pól. Gdy liczy się też kierunek jazdy robota, pól jest jeszcze więcej.
- **Liczby modeli.** Prawdopodobieństwa poślizgu i błędów czujnika trzeba zmierzyć. Zbyt optymistyczne liczby dają przekonanie zbyt pewne siebie (eksperyment 3).
- **Porwany robot.** Gdy ktoś przeniesie robota w inne miejsce, model ruchu tego nie przewiduje. Filtr, który był pewny, może długo trzymać się starego miejsca. Pomaga dopuszczenie w modelu ruchu małej szansy na przeniesienie w dowolne miejsce.
- **Ciągłe położenie.** Prawdziwy robot nie jeździ po polach. Dla położenia ciągłego używa się filtru Kalmana, gdy przekonanie można opisać rozkładem normalnym, albo filtru cząsteczkowego, który zamiast listy pól trzyma próbkę możliwych położeń, podobnie jak próbkowanie w lekcji 6.2.

## Prześledź ręcznie

### Przykład rozwiązany: sześć pól i jedna stacja

Pętla ma 6 pól i stację przy polu 0. Robot czasem zostaje w miejscu. Kolejne zdarzenia to odczyt „stacja”, ruch o jedno pole i odczyt „brak stacji”:

<!-- generated:filter-trace example=corridor_worked lang=pl -->
Korytarz to pętla 6 pól, od 0 do 5; po polu 5 jest znowu pole 0. „S” oznacza stację ładowania.

| Pole | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| Stacja | S | | | | | |

- model ruchu: P(krok = 0) = 0,2, P(krok = 1) = 0,8;
- model czujnika: P(„stacja” | pole ze stacją) = 0,9, P(„stacja” | pole bez stacji) = 0,1;
- zdarzenia po kolei: odczyt „stacja”, ruch, odczyt „brak stacji”;
- na początku robot może być na każdym polu z tym samym prawdopodobieństwem.

**Zdarzenie 1: odczyt „stacja”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed odczytem | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | ≈ 0,1667 | 1 |
| P(„stacja” \| pole) | 0,9 | 0,1 | 0,1 | 0,1 | 0,1 | 0,1 | |
| Iloczyn | 0,15 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,0167 | ≈ 0,2333 |
| Po odczycie | ≈ 0,6429 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |

**Zdarzenie 2: ruch.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed ruchem | ≈ 0,6429 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |
| Po ruchu | ≈ 0,1857 | ≈ 0,5286 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |

Na przykład pole 1 po ruchu: 0,2 · 0,0714 (robot był na polu 1 i został) + 0,8 · 0,6429 (był na polu 0 i przesunął się o 1) ≈ 0,529.

**Zdarzenie 3: odczyt „brak stacji”.**

| | 0 | 1 | 2 | 3 | 4 | 5 | Suma |
|---|---|---|---|---|---|---|---|
| Przed odczytem | ≈ 0,1857 | ≈ 0,5286 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | ≈ 0,0714 | 1 |
| P(„brak stacji” \| pole) | 0,1 | 0,9 | 0,9 | 0,9 | 0,9 | 0,9 | |
| Iloczyn | ≈ 0,0186 | ≈ 0,4757 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,0643 | ≈ 0,7514 |
| Po odczycie | ≈ 0,0247 | ≈ 0,6331 | ≈ 0,0856 | ≈ 0,0856 | ≈ 0,0856 | ≈ 0,0856 | 1 |

Po wszystkich zdarzeniach najbardziej prawdopodobne jest pole 1, P ≈ 0,633.
<!-- /generated -->

Po pierwszym odczycie pole 0 ma prawdopodobieństwo 0,643. Odczyt „stacja” jest 9 razy bardziej prawdopodobny przy stacji niż przy pustym polu, ale pustych pól jest 5, więc nie wszystko skupia się na polu 0. Ruch przenosi większość tego prawdopodobieństwa na pole 1. Odczyt „brak stacji” obniża pole 0 i podnosi pozostałe, a najbardziej prawdopodobne zostaje pole 1.

### Twoja kolej

Pętla ma 5 pól i stacje przy polach 1 i 2. Robot czasem przejeżdża dwa pola zamiast jednego. Zdarzenia są takie same jak w przykładzie:

<!-- generated:filter-trace example=corridor_exercise lang=pl show=inputs -->
Korytarz to pętla 5 pól, od 0 do 4; po polu 4 jest znowu pole 0. „S” oznacza stację ładowania.

| Pole | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Stacja | | S | S | | |

- model ruchu: P(krok = 1) = 0,7, P(krok = 2) = 0,3;
- model czujnika: P(„stacja” | pole ze stacją) = 0,8, P(„stacja” | pole bez stacji) = 0,1;
- zdarzenia po kolei: odczyt „stacja”, ruch, odczyt „brak stacji”;
- na początku robot może być na każdym polu z tym samym prawdopodobieństwem.
<!-- /generated -->

Wpisz w `task.py`:

- `AFTER_READING`: przekonanie po pierwszym odczycie;
- `AFTER_MOVE`: przekonanie po ruchu;
- `AFTER_SECOND_READING`: przekonanie po drugim odczycie;
- `MOST_LIKELY_CELL`: numer najbardziej prawdopodobnego pola na końcu.

## Własności

| | Filtr Bayesa na siatce |
|---|---|
| Wynik | rozkład P(pole \| wszystkie ruchy i odczyty) |
| Koszt kroku | O(*n* · *k*) działań dla *n* pól i *k* możliwych przesunięć |
| Pamięć | *n* liczb, bez historii odczytów (założenie Markowa) |
| Przewidywanie | zachowuje sumę 1, rozmywa przekonanie |
| Aktualizacja | zwykle wyostrza przekonanie; odczyt niemożliwy przy tym przekonaniu nie ma wyniku |
| Symetryczny korytarz | przekonanie nie skupia się na jednym polu |
| Kalibracja | tylko wtedy, gdy modele ruchu i czujnika są prawdziwe |

## Częste błędy

1. **Brak pętli.** `predict` pomija pola za końcem listy albo z niej wychodzi. Prawdopodobieństwo z ostatnich pól „spada” z korytarza i suma maleje. Pole po polu *n* − 1 to pole 0: licz numer pola modulo *n*.
2. **Ruch do tyłu.** `predict` przenosi `belief[i]` na pole *i* − krok. Przekonanie jedzie wtedy w przeciwną stronę niż robot.
3. **Nadpisywanie zamiast dodawania.** `predict` przypisuje wartość polu docelowemu zamiast ją do niego dodawać. Gdy na jedno pole trafiają udziały z dwóch pól, zostaje tylko ostatni.
4. **Iloczyny bez normalizacji.** `update` zwraca iloczyny przekonania i wiarygodności bez dzielenia przez ich sumę. Wynik nie sumuje się do 1.
5. **Zapomniane przekonanie.** `update` normalizuje samą wiarygodność. Filtr zapomina wtedy wszystko, co wiedział przed odczytem.
6. **Zmiana przekonania w miejscu.** `update` mnoży i dzieli listę `belief`, którą dostał. Wynik jest poprawny, ale wywołujący traci stare przekonanie.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Każde przekonanie to lista pięciu liczb dla pól 0, 1, 2, 3 i 4, zaokrąglonych do trzech miejsc po przecinku i zapisanych z kropką dziesiętną. Testy przyjmują błąd do 0,002 na każdym polu.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje według pseudokodu:

- `predict(belief, motion)`: nowe przekonanie po ruchu. `belief[i]` trafia na pole `(i + step) % n` z prawdopodobieństwem `motion[step]`;
- `update(belief, likelihood)`: nowe przekonanie po odczycie, czyli iloczyny `belief[i] * likelihood[i]` podzielone przez ich sumę. Gdy wszystkie iloczyny są zerami, funkcja zgłasza błąd (`ValueError` albo `ZeroDivisionError` ze zwykłego dzielenia).

Przekonanie i wiarygodność to listy liczb, po jednej na pole. Model ruchu to słownik {krok: prawdopodobieństwo}. Krok może być równy 0 albo większy niż *n*. Żadna z funkcji nie zmienia argumentów.

Testy sprawdzają:

- `predict` na przykładach: pewny krok o jedno i o dwa pola, postój, dwa pola trafiające na jedno i rozmywanie przekonania;
- `predict` na końcu pętli: z ostatniego pola na pole 0, krok dłuższy niż pętla i pętla z jednego pola;
- `update` na przykładach, w tym z zerami w przekonaniu i w wiarygodności oraz z wiarygodnością taką samą na każdym polu;
- że `update` zgłasza błąd przy niemożliwym odczycie;
- że obie funkcje nie zmieniają argumentów;
- cały filtr na pętli magazynu: dwa przejazdy po 60 kroków, w których Twoje przekonanie po każdym kroku jest takie samo jak w wersji wzorcowej.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/04_bayes_filter
```

Zacznij od `predict`, potem napisz `update`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego po pierwszym odczycie „stacja” przekonanie ma kilka szczytów i co później rozstrzyga między nimi.
- Potrafisz wyjaśnić, dlaczego przy stacjach w równych odstępach filtr nigdy nie jest pewny.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia `predict`.** Rozdawanie (z każdego pola do przodu) i zbieranie (na każde pole z pól za nim) dają ten sam wynik. Testy przyjmują oba.
- **Tego, czy modele są prawdziwe.** Liczby poślizgu i czujnika są przykładowe. Co dają złe liczby, pokazuje eksperyment 3.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czego filtr nie może wiedzieć.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jeden przejazd po pętli: przekonanie po każdym kroku i prawdziwe położenie robota.
2. Lepszy czujnik czy pewniejszy ruch: po ilu krokach filtr jest pewny i jak często się wtedy myli.
3. Czy 0,8 znaczy 80%: kalibracja filtru, który zna czujnik, i filtru, który zbyt mocno mu ufa.
4. Stacje w równych odstępach i po przesunięciu jednej z nich.
5. Twoja kolej: własny korytarz, ruch i czujnik.

## Pytania kontrolne

1. Dlaczego przewidywanie nigdy nie zwiększa największego prawdopodobieństwa? Czy aktualizacja może je zmniejszyć? Podaj przykład.
2. Model ruchu zakłada, że koła nigdy się nie ślizgają (P(krok = 1) = 1), a czujnik nigdy się nie myli (P(„stacja” | pole ze stacją) = 1 i P(„stacja” | pole bez stacji) = 0). Co się stanie, gdy koła raz się poślizgną?
3. Ktoś przenosi robota, który był pewny swojego położenia, na drugi koniec pętli. Co zrobi filtr? Jak zmienić model ruchu, żeby szybciej się odnalazł, i ile to kosztuje?
4. W eksperymencie 2 filtr ogłasza pewność, gdy największe prawdopodobieństwo przekracza 0,8. Jaki odsetek pomyłek przy takiej regule jest zgodny z kalibracją? Czy wyniki eksperymentu są z tym zgodne?
5. Robot pracuje obok ludzi i zwalnia, gdy jest blisko stanowiska pakowania. Jak pewne musi być jego przekonanie, zanim przyspieszy? Kto powinien ustalić ten próg?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: predict</summary>

Zacznij od listy zer `new = [0.0] * n`. Dla każdego pola `i` i każdej pary `step, p` z `motion.items()` dodaj `belief[i] * p` do `new[(i + step) % n]`. Operator `%` zawija numer pola na początek pętli.

</details>

<details>
<summary>Podpowiedź 2: update</summary>

Policz listę iloczynów `belief[i] * likelihood[i]` i jej sumę. Jeśli suma jest równa 0, zgłoś `ValueError`. W przeciwnym razie zwróć nową listę, w której każdy iloczyn jest podzielony przez sumę.

</details>

<details>
<summary>Podpowiedź 3: część A</summary>

Licz w tabeli z kolumną na każde pole, jak w przykładzie rozwiązanym. Przy ruchu zapytaj o każde pole *j*: skąd robot mógł na nie trafić? Z pola *j* − 1 krokiem 1 albo z pola *j* − 2 krokiem 2, licząc numery modulo 5.

</details>

## Co zapamiętać

- Położenie, którego robot nie widzi, opisuje rozkład na polach: przekonanie.
- Filtr Bayesa powtarza dwa kroki. Ruch przesuwa i rozmywa przekonanie (prawo prawdopodobieństwa całkowitego), a odczyt je wyostrza (twierdzenie Bayesa).
- Dzięki założeniu Markowa przekonanie streszcza całą historię i starych odczytów nie trzeba pamiętać.
- Gdy różne miejsca wyglądają tak samo, żaden filtr ich nie odróżni. Punkty orientacyjne muszą być rozróżnialne.
- Pewność filtru jest warta tyle, ile modele ruchu i czujnika.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/04_bayes_filter/](../../../solutions/06_uncertainty/04_bayes_filter/).
- Lekcja 6.5 pyta, kiedy opłaca się zdobyć więcej informacji, zanim podejmie się decyzję, a w lekcji 6.6 klasyfikator uczy się rozpoznawać usterki z danych.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 14.1–14.3 (filtrowanie, ukryte modele Markowa, przykład lokalizacji) i 26.4.1 (lokalizacja robota).
- S. Thrun, W. Burgard, D. Fox, *Probabilistic Robotics*, MIT Press, 2005, rozdz. 2 (filtr Bayesa), 4.1 (filtr histogramowy) i 7–8 (lokalizacja robota mobilnego).
- D. Fox, W. Burgard, S. Thrun, „Markov localization for mobile robots in dynamic environments”, *Journal of Artificial Intelligence Research* 11, 1999, s. 391–427.
