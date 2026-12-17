[English](answers.md) | **Polski**

# Lekcja 8.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/08_reinforcement_learning/03_value_iteration/README.pl.md).

## Część A

```python
Q_NORTH = -5.0
Q_EAST = -7.9
BEST_ACTION = "N"

AFTER_SWEEP_5 = (-5.0, -5.0, -4.0, -1.0)
SWEEPS = 7
```

### 1. Aktualizacja przy kałuży

<!-- generated:bellman-update example=bellman_exercise lang=pl -->
Pole (2, 2) w hali z poślizgiem *p* = 0,1: robot jedzie w wybranym kierunku z prawdopodobieństwem 0,8, a z prawdopodobieństwem 0,1 zsuwa się w każdą z dwóch stron. Każdy ruch, także odbicie od ściany, to nagroda −1. Wjazd w kałużę to nagroda −50 i koniec epizodu. γ = 1.

Obecne wartości: N: −4, E: −2, S: kałuża, W: −6.

*Q*(*s*, *a*) to suma po wynikach akcji: prawdopodobieństwo · (nagroda + γ · wartość następnego pola). Gdy wynik kończy epizod, zostaje samo prawdopodobieństwo · nagroda.

| Akcja | Wyniki: kierunek, prawdopodobieństwo · (nagroda + γ · wartość) | *Q*(*s*, *a*) |
|---|---|---|
| N | N: 0,8 · (−1 + (−4)); W: 0,1 · (−1 + (−6)); E: 0,1 · (−1 + (−2)) | −4 − 0,7 − 0,3 = −5 |
| E | E: 0,8 · (−1 + (−2)); N: 0,1 · (−1 + (−4)); S: 0,1 · (−50) | −2,4 − 0,5 − 5 = −7,9 |
| S | S: 0,8 · (−50); E: 0,1 · (−1 + (−2)); W: 0,1 · (−1 + (−6)) | −40 − 0,3 − 0,7 = −41 |
| W | W: 0,8 · (−1 + (−6)); S: 0,1 · (−50); N: 0,1 · (−1 + (−4)) | −5,6 − 5 − 0,5 = −11,1 |

Największe *Q* ma akcja N, więc nowa wartość pola to *V*(*s*) = max *Q*(*s*, ·) = −5.
<!-- /generated -->

Wschód prowadzi do pola o najlepszej wartości (−2), ale jeden z jego poślizgów kończy się w kałuży. Ten poślizg zdarza się tylko z prawdopodobieństwem 0,1, lecz kosztuje 50, więc dokłada do *Q*(*s*, E) aż −5. Poślizgi przy ruchu na północ prowadzą na wschód i na zachód, a średnia ich wyników (−3 i −7) jest równa wynikowi ruchu na północ (−5). Dlatego *Q*(*s*, N) = −5 przy każdym poślizgu.

### 2. Przebiegi na korytarzu

<!-- generated:sweep-table example=sweeps_exercise lang=pl -->
Mapa (`R` to start, `D` dok, `~` strefa wolnej jazdy):

```text
#######
#R..~D#
#######
```

Bez poślizgu, γ = 1. Nagroda za ruch to minus jego koszt: wjazd w strefę wolnej jazdy kosztuje 3, każdy inny ruch i odbicie od ściany 1. Wszystkie wartości zaczynają od 0, a dok zawsze ma wartość 0. Jeden przebieg liczy nową wartość każdego pola z wartości z poprzedniego przebiegu.

| Przebieg | (1, 1) | (1, 2) | (1, 3) | (1, 4) | Największa zmiana |
|---|---|---|---|---|---|
| 1 | −1 | −1 | −1 | −1 | 1 |
| 2 | −2 | −2 | −2 | −1 | 1 |
| 3 | −3 | −3 | −3 | −1 | 1 |
| 4 | −4 | −4 | −4 | −1 | 1 |
| 5 | −5 | −5 | −4 | −1 | 1 |
| 6 | −6 | −5 | −4 | −1 | 1 |
| 7 | −6 | −5 | −4 | −1 | 0 |

Przebieg 7 nie zmienia już żadnej wartości, więc iteracja kończy się po 7 przebiegach.
<!-- /generated -->

Bez poślizgu wartość pola po *k* przebiegach to −min(*k*, *T*), gdzie *T* to czas dojazdu z tego pola do doku. Pole w strefie wolnej jazdy ma *T* = 1, bo do doku jest jeden zwykły wjazd. Pole przed strefą ma *T* = 4: 3 za wjazd w strefę i 1 za wjazd do doku. Dalej jest 5, a na starcie 6. Po piątym przebiegu wartości to więc (−5, −5, −4, −1). Wartość startu ustala się w szóstym przebiegu, a siódmy niczego już nie zmienia. Też się liczy, bo dopiero on pokazuje, że wartości przestały się zmieniać.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `action_value` sumuje po wynikach akcji i do `values` zagląda tylko wtedy, gdy wynik nie kończy epizodu. `value_iteration` buduje w każdym przebiegu nowy słownik z wartości poprzedniego przebiegu, a stanom końcowym daje 0,0. `extract_policy` przechodzi po akcjach po kolei i zmienia kandydata tylko wtedy, gdy nowa wartość jest większa o więcej niż `TIE`.

Alternatywy:

- [value_iteration_in_place.py](alternatives/value_iteration_in_place.py) nadpisuje wartości w trakcie przebiegu i od razu korzysta z nowych. Zbiega do tych samych wartości, zwykle w mniejszej liczbie przebiegów: w hali `strip` przy poślizgu 0,2 w 69 zamiast 116. Na halach bez poślizgu liczba przebiegów jest taka sama;
- [extract_policy_with_max_key.py](alternatives/extract_policy_with_max_key.py) najpierw szuka największej wartości funkcją `max`, a potem bierze pierwszą akcję, której wartość jest od niej mniejsza najwyżej o `TIE`.

## Pytania kontrolne

### 1. Która akcja wygrywa w ćwiczeniu 1

Wartość akcji to średnia ze wszystkich jej wyników, a nie wartość pola, które akcja wskazuje. Wschód z prawdopodobieństwem 0,1 kończy się w kałuży za −50, a to dokłada −5 do średniej. Przy poślizgu *p* wartość wschodu to −3 − 49*p*: −3 za ruch na wschód i jego wartość, a z każdym poślizgiem dochodzi kara. Wartość północy to −5 przy każdym *p*, bo jej poślizgi na wschód (−3) i na zachód (−7) dają średnio tyle samo co ruch na północ. Wschód wygrywa, gdy −3 − 49*p* > −5, czyli przy poślizgu mniejszym niż 2/49 ≈ 0,041.

Dobra odpowiedź zawiera:

- wyjaśnienie, że wartość akcji to średnia ważona prawdopodobieństwami wyników, a poślizg w kałużę kosztuje dużo nawet przy małym prawdopodobieństwie;
- próg poślizgu (ok. 0,041) albo przynajmniej poprawny sposób, jak go wyznaczyć.

### 2. Liczba przebiegów w dużej hali

Bez poślizgu i bez stref wolnej jazdy wartość pola ustala się w przebiegu o numerze równym liczbie ruchów z tego pola do doku. Pole oddalone o 60 ruchów zna swoją wartość po 60 przebiegach, a 61. przebieg pokazuje, że nic się już nie zmienia. Każdy przebieg odwiedza każdy stan i każdą akcję, więc czas rośnie jak liczba stanów razy odległość. W bardzo dużej hali to dużo pracy, a poślizg wydłuża ją jeszcze bardziej. Gdy świat jest deterministyczny, a start jeden, taniej jest użyć A*, który rozwija tylko pola na dobrej drodze. W dużych światach z poślizgiem wartości przybliża się funkcją i aktualizuje tylko stany, przez które robot naprawdę przejeżdża.

Dobra odpowiedź zawiera:

- 61 przebiegów i wyjaśnienie: jedno pole na przebieg plus przebieg bez zmian;
- wniosek, że koszt rośnie z liczbą stanów i z odległością, oraz przynajmniej jeden sposób, jak go ograniczyć.

### 3. Kiedy Q-learning mimo wszystko

Iteracja wartości potrzebuje pełnego modelu: wszystkich wyników każdej akcji z prawdopodobieństwami i nagrodami. Q-learning jest właściwym wyborem, gdy takiego modelu nie ma albo nie da się mu ufać, np. gdy poślizgu nikt nie zmierzył, zależy on od rzeczy, których model nie zna, albo świat się zmienia. Również wtedy, gdy jest tylko symulator, który da się uruchamiać, ale nie da się z niego odczytać prawdopodobieństw. Gdy stanów jest bardzo dużo, przebieg po wszystkich jest za drogi, a uczenie z doświadczenia odwiedza tylko stany, które naprawdę się zdarzają.

Dobra odpowiedź zawiera:

- warunek iteracji wartości: znany i wiarygodny model, do którego da się zajrzeć;
- przynajmniej dwie sytuacje, w których ten warunek nie zachodzi albo przebieg po wszystkich stanach jest za drogi.

### 4. Błędny model

Plan z poślizgiem 0,05 ma w tej hali tę samą politykę co plan z prawdziwym poślizgiem 0,2, bo już przy 0,05 opłaca się odjechać od wody. Polityka jest więc dobra, ale obietnica fałszywa: robot spodziewa się kosztu 13,03, a płaci 22,19. Gdy planuje czas dostaw albo ładowanie baterii, pomyli się o 70%. Plan bez poślizgu jedzie wzdłuż kałuż i kosztuje 41,85, prawie dwa razy więcej niż najlepszy. Robot, który dostał model od serwisu, powinien go sprawdzać: porównywać przewidywane wyniki ruchów i koszty z tym, co naprawdę się dzieje, i poprawiać model, gdy się różnią.

Dobra odpowiedź zawiera:

- rozróżnienie: lekki błąd daje dobrą politykę i złą obietnicę, duży błąd złą politykę;
- wniosek, że model trzeba sprawdzać na danych z jazdy, i skutek fałszywej obietnicy dla planowania.

### 5. Agent, który wjeżdża w −1

To nie błąd agenta. Przy nagrodzie −2 za krok jeden ruch kosztuje tyle, ile wynosi różnica między wyjściami (+1 i −1). Bez poślizgu obie drogi z pola (3, 2) dają −3: wjazd w −1 to −2 − 1, a dwa ruchy do +1 to −4 + 1. Szalę przechyla poślizg, bo dłuższa droga dłużej na niego naraża. Wjazd w −1 daje średnio −3,57, a ruch w górę, w stronę +1, −3,84. Agent maksymalizuje dokładnie tę nagrodę, którą dostał. Nagroda mówi mu, że szybki koniec jest ważniejszy niż to, którym wyjściem wyjdzie. Jeśli chcieliśmy, żeby zawsze jechał do +1, nagroda wyraża co innego. Nagrodę trzeba więc dobierać tak, żeby zamierzone zachowanie było najlepsze, i sprawdzać, co agent z nią robi. Do tego wraca lekcja 8.4.

Dobra odpowiedź zawiera:

- porównanie: przy −2 za krok dodatkowy ruch kosztuje tyle, ile daje lepsze wyjście, a poślizg przechyla szalę na korzyść szybkiego końca;
- wniosek, że agent optymalizuje zapisaną nagrodę, a nie nasze intencje, więc nagroda jest specyfikacją zachowania.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, świat 4 × 3, nagroda za krok −0,04 / −0,4 / −2 | 37 / 30 / 32 przebiegi, poniżej 1 ms; wartości (1, 1), (3, 3), (1, 3), (4, 1) przy −0,04: 0,705, 0,918, 0,812, 0,388, jak w tabeli lekcji (w 4. wydaniu książki o 0,04 więcej) |
| Eksperyment 2, hala `strip`, przebiegi przy γ = 1 (poślizg 0 / 0,05 / 0,1 / 0,2) | 12 / 40 / 57 / 116, od 0,7 do 6,6 ms |
| Eksperyment 2, przebiegi przy γ = 0,9 | 12 / 36 / 48 / 79, od 0,8 do 4,7 ms |
| Eksperyment 3, poślizg 0,1: iteracja wartości | 57 przebiegów, ok. 3 ms, koszt 15,32 |
| Eksperyment 3, Q-learning z pakietu, 300 epizodów (α = 0,1, ε = 0,1, ziarno 0) | 9864 kroki, 29 ms, koszt 17,54; ta sama akcja w 25 z 29 pól; tam, gdzie akcje się różnią, jazda według Q-learningu kosztuje więcej, np. z pola (3, 3) 24,30 zamiast 12,75 |
| Eksperyment 3, Q-learning, 2000 epizodów | 38 303 kroki, 110 ms, koszt 15,32; ta sama akcja we wszystkich 29 polach |
| Eksperyment 4, prawdziwy poślizg 0,2: założony poślizg / obiecany koszt / prawdziwy koszt | 0: 9,00 / 41,85; 0,02: 11,77 / 25,23; 0,05: 13,03 / 22,19; 0,1: 15,32 / 22,19; 0,2: 22,19 / 22,19 |
| Czas działania notebooka | 10–13 s na wersję językową |
