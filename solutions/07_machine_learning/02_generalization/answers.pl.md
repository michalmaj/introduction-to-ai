[English](answers.md) | **Polski**

# Lekcja 7.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/02_generalization/README.pl.md).

## Część A

```python
ACCURACY = 0.667
ACCURACY_ON_BROKEN = 0.400
MISSED_BROKEN = 3
ALWAYS_WAIT = 0.583
BEST_K = 9
BEST_MEAN = 0.913
```

<!-- generated:confusion-table example=evaluation_exercise lang=pl -->
| Robot | Prawdziwa etykieta | Przewidziana etykieta |
|---|---|---|
| 1 | `wait` | `wait` |
| 2 | `wait` | `wait` |
| 3 | `reduce_load` | `wait` |
| 4 | `wait` | `wait` |
| 5 | `replace_battery` | `replace_battery` |
| 6 | `wait` | `reduce_load` |
| 7 | `reduce_load` | `reduce_load` |
| 8 | `wait` | `wait` |
| 9 | `wait` | `wait` |
| 10 | `repair_charger` | `wait` |
| 11 | `wait` | `wait` |
| 12 | `reduce_load` | `wait` |

Macierz pomyłek: wiersz to prawdziwa etykieta, kolumna to przewidziana.

| | `wait` | `replace_battery` | `repair_charger` | `reduce_load` |
|---|---|---|---|---|
| `wait` | 6 | 0 | 0 | 1 |
| `replace_battery` | 0 | 1 | 0 | 0 |
| `repair_charger` | 1 | 0 | 0 | 0 |
| `reduce_load` | 2 | 0 | 0 | 1 |

- Trafność: 8 z 12 robotów, 8 / 12 ≈ 0,667.
- Trafność na zepsutych robotach: 2 z 5, 2 / 5 = 0,4.
- Zepsute roboty uznane za sprawne (przewidziane `wait`): 3.
- Odpowiedź „zawsze `wait`”: 7 z 12, 7 / 12 ≈ 0,583.
<!-- /generated -->

Model trafił w 8 z 12 robotów. Zepsute roboty to 3, 5, 7, 10 i 12: rozpoznał dwa z nich (5 i 7), a trzy uznał za sprawne. Reguła „zawsze `wait`” trafia w 7 sprawnych robotów z 12, czyli niewiele mniej niż model, który do tego wysłał jednego sprawnego robota (6) do zmniejszenia ładunku.

<!-- generated:cv-table example=cv_exercise lang=pl -->
Trafność na części walidacyjnej każdego podziału (przykładowe liczby do ćwiczenia):

| *k* | Podział 1 | Podział 2 | Podział 3 | Średnia |
|---|---|---|---|---|
| 1 | 0,86 | 0,9 | 0,88 | 0,88 |
| 3 | 0,91 | 0,89 | 0,92 | ≈ 0,9067 |
| 9 | 0,93 | 0,9 | 0,91 | ≈ 0,9133 |
| 25 | 0,92 | 0,91 | 0,9 | 0,91 |

Najwyższa średnia: *k* = 9, (0,93 + 0,9 + 0,91) / 3 ≈ 0,913.
<!-- /generated -->

*k* = 9 wygrywa z *k* = 25 o 0,003, czyli o mniej niż jednego robota na sto. Przy innym podziale kolejność mogłaby się odwrócić. Taka różnica mówi raczej, że *k* od 9 do 25 są podobnie dobre, niż że 9 jest najlepsze.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `k_fold_splits` daje kolejne bloki indeksów, a granice liczy przez `j * n // folds`, więc ostatnia część kończy się dokładnie na *n*. `cross_validate` buduje część uczącą z indeksów podziału w ich kolejności i liczy średnią trafności części. `choose_k` zmienia wybór tylko przy wyniku ściśle większym.

Alternatywy:

- [k_fold_round_robin.py](alternatives/k_fold_round_robin.py) rozdaje indeksy po kolei: indeks *i* trafia do części *i* mod *K*. Części nie są blokami, ale spełniają wszystkie warunki zadania;
- [confusion_with_counter.py](alternatives/confusion_with_counter.py) liczy pary (prawdziwa, przewidziana) przez `collections.Counter`, a potem wypełnia tabelę wszystkich par etykiet.

## Pytania kontrolne

### 1. Skąd 100%

Każdy robot z dziennika uczącego jest swoim własnym najbliższym sąsiadem, w odległości 0. 1-NN zwraca więc jego własną etykietę: zamiast sprawdzać wiedzę, sprawdza pamięć. Ta liczba nic nie mówi o nowych robotach, na których 1-NN ma 89,7%. Kto chwali model trafnością na danych uczących, obiecuje więcej, niż model da.

Dobra odpowiedź zawiera:

- że model z *k* = 1 pamięta dane uczące, a każdy robot znajduje samego siebie;
- że o generalizacji mówi tylko wynik na danych, których model nie widział.

### 2. *k* wybrane na zbiorze testowym

Zbiór testowy posłużył do wyboru, więc przestał być niezależnym sprawdzianem. Najlepszy z ośmiu wyników jest zawyżony: częściowo jest dobry, bo *k* jest dobre, a częściowo dlatego, że akurat te 1000 robotów mu sprzyja. Uczciwie wybiera się *k* walidacją na danych uczących (zbiorem walidacyjnym albo walidacją krzyżową), a zbiór testowy otwiera się raz, dla wybranego *k*. W eksperymencie 4 walidacja krzyżowa wybiera *k* = 15 i wynik testowy to 92,1%. Ta sama liczba co przy wyborze na teście, ale teraz jest uczciwa, bo wybór nie zależał od zbioru testowego.

Dobra odpowiedź zawiera:

- że wybór na zbiorze testowym zawyża ocenę;
- walidację (albo walidację krzyżową) do wyboru i jedną ocenę na zbiorze testowym na końcu.

### 3. Błędne etykiety

1-NN odpowiada etykietą jednego robota, więc każda błędna etykieta wytwarza wokół siebie obszar błędnych odpowiedzi. Przy *k* = 15 o odpowiedzi decyduje większość z piętnastu sąsiadów i pojedyncza pomyłka zostaje przegłosowana. Duże *k* nie zawsze się opłaca: przy *k* = 101 trafność spada do 89,8% nawet z błędnymi etykietami, a bez nich do 89,9%, bo model jest niedouczony i gubi rzadkie usterki. Dobre *k* zależy od tego, ile w danych jest szumu, i trzeba je wybrać walidacją.

Dobra odpowiedź zawiera:

- że większe *k* uśrednia etykiety wielu sąsiadów i przegłosowuje pojedyncze błędy;
- że zbyt duże *k* niedoucza model, więc *k* wybiera się walidacją.

### 4. Technik czy kNN

Nie ma jednej dobrej odpowiedzi, liczy się uzasadnienie. kNN jest trafniejszy ogólnie (92,1% wobec 88,7%), lepiej rozpoznaje przeciążenia (66 wobec 47 ze 102) i rzadziej wysyła sprawne roboty do naprawy (12 wobec 35). Reguły technika lepiej radzą sobie z rzadkimi usterkami (5 z 6 robotów z `full_service`, 11 z 15 zepsutych ładowarek), umieją wyjaśnić odpowiedź i łatwo je sprawdzić. Rozsądne wyjście to połączenie obu: kNN podpowiada, a reguła „dwie usterki naraz to pełny serwis” albo przegląd człowieka pilnuje przypadków, w których pomyłka kosztuje najwięcej. Liczą się też koszty pomyłek (lekcja 6.3), kto będzie utrzymywał reguły albo model i kto odpowiada za decyzję.

Dobra odpowiedź zawiera:

- porównanie nie tylko trafności, ale też rzadkich usterek albo kosztów pomyłek;
- wyjaśnialność, utrzymanie albo odpowiedzialność.

### 5. Cieplejszy magazyn

Oba podejścia zakładają, że temperatura znaczy to samo co w dzienniku. kNN standaryzuje nowe roboty statystykami starego dziennika, więc sprawny robot o 5 °C cieplejszy wygląda jak robot bliżej przeciążonych. Reguła `motor_temp > 56` też zaczyna działać dla zdrowych silników. Sprawdziłem to na robotach testowych z temperaturą podniesioną o 5 °C. kNN wysyła do naprawy 35 sprawnych robotów zamiast 12, a reguły technika 70 zamiast 35. Trafność spada odpowiednio z 92,1% do 91,2% i z 88,7% do 86,7%. Takie przesunięcie widać, zanim pojawią się błędne naprawy: wystarczy porównać rozkłady pomiarów w nowym magazynie z dziennikiem. Potem trzeba sprawdzić model na próbce robotów z nowego magazynu z potwierdzoną naprawą i w razie potrzeby nauczyć go od nowa albo przesunąć progi.

Dobra odpowiedź zawiera:

- że zmienia się rozkład danych, a model i reguły tego nie wiedzą;
- porównanie rozkładów pomiarów albo sprawdzenie na danych z nowego miejsca przed wdrożeniem.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, *k* = 1 / 3 / 15 / 51 / 101, dziennik uczący | 100% / 95,2% / 92,6% / 91,0% / 89,9% |
| Eksperyment 1, to samo, roboty testowe | 89,7% / 92,0% / 92,1% / 91,0% / 89,9% |
| Eksperyment 2, zmienione etykiety | 243 z 2000 |
| Eksperyment 2, błędne etykiety, *k* = 1 / 15 / 101 | 79,7% / 91,7% / 89,8% |
| Eksperyment 2, cztery cechy z szumu, *k* = 1 / 5 / 15 / 101 | 88,7% / 91,4% / 90,9% / 87,7% |
| Eksperyment 3, 50 robotów uczących, *k* = 1 / 15 | 87,3% / 83,9%; na zepsutych 41,9% / 0,6% |
| Eksperyment 3, 200 robotów | 89,0% / 89,1%; na zepsutych 55,7% / 35,0% |
| Eksperyment 3, 2000 robotów | 89,7% / 92,1%; na zepsutych 63,6% / 58,6% |
| Eksperyment 4, 500 robotów, 5 części, *k* = 1 / 5 / 15 | 0,902 / 0,910 / 0,908; `choose_k` wybiera 5 |
| Eksperyment 4, 2000 robotów, *k* = 1 / 5 / 9 / 15 / 51 | 0,892 / 0,914 / 0,9165 / 0,919 / 0,903; wybrane *k* = 15 |
| Eksperyment 4, wybrane *k* na robotach testowych | 92,1%; na zepsutych 58,6% |
| Eksperyment 5, technik | 88,7%; na zepsutych 51,9%; 35 sprawnych robotów wysłanych do naprawy |
| Eksperyment 5, kNN, *k* = 15 | 92,1%; na zepsutych 58,6%; 12 sprawnych robotów wysłanych do naprawy |
| Eksperyment 6, próg `motor_temp > 53`, dziennik uczący | 87,9%; rozpoznane przeciążenia 145 z 203; 120 z 1668 sprawnych wysłanych do naprawy |
| Czas notebooka | ok. 13 s na wersję językową |

Na 500 robotach walidacja wybiera *k* = 5, a na 2000 robotach *k* = 15. Przy większej liczbie danych opłaca się więcej sąsiadów, zgodnie z krzywą uczenia z eksperymentu 3. W eksperymencie 6 niższy próg temperatury łapie więcej przeciążeń, ale wysyła do naprawy dużo więcej sprawnych robotów, więc trafność spada. Z oryginalnym progiem 56 °C reguły technika mają na dzienniku uczącym 89,1%, rozpoznają 126 z 203 przeciążeń i wysyłają do naprawy 79 sprawnych robotów.
