[English](answers.md) | **Polski**

# Lekcja 7.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/01_learning_from_data/README.pl.md).

## Część A

```python
NEAREST_RAW = 4
NEAREST_SCALED = 3
SCALED_DISTANCE_TO_3 = 0.583
LABEL_1NN = "replace_battery"
LABEL_3NN = "wait"
```

<!-- generated:knn-table example=knn_exercise lang=pl -->
Roboty z dziennika i nowy robot:

| Robot | `voltage` | `charge_minutes` | Etykieta |
|---|---|---|---|
| 1 | 25,1 | 64 | `wait` |
| 2 | 24,2 | 88 | `replace_battery` |
| 3 | 24,45 | 61 | `replace_battery` |
| 4 | 25,3 | 67 | `wait` |
| 5 | 24,9 | 98 | `repair_charger` |
| 6 | 25 | 57 | `wait` |
| nowy | 24,3 | 66 | ? |

Średnie z dziennika: `voltage` 25, `charge_minutes` 61. Odchylenia standardowe: `voltage` 0,5, `charge_minutes` 10.

Standaryzacja zamienia wartość *x* na (*x* − średnia) / odchylenie. Nowy robot: `voltage` (24,3 − 25) / 0,5 = −1,4, `charge_minutes` (66 − 61) / 10 = 0,5.

| Robot | `voltage` po standaryzacji | `charge_minutes` po standaryzacji | Odległość w jednostkach pomiaru | Odległość po standaryzacji |
|---|---|---|---|---|
| 1 | 0,2 | 0,3 | ≈ 2,1541 | ≈ 1,6125 |
| 2 | −1,6 | 2,7 | ≈ 22,0002 | ≈ 2,2091 |
| 3 | −1,1 | 0 | ≈ 5,0022 | ≈ 0,5831 |
| 4 | 0,6 | 0,6 | ≈ 1,4142 | ≈ 2,0025 |
| 5 | −0,2 | 3,7 | ≈ 32,0056 | ≈ 3,4176 |
| 6 | 0 | −0,4 | ≈ 9,0272 | ≈ 1,6643 |

- W jednostkach pomiaru najbliżej są roboty 4, 1, 3. 1-NN: `wait` (robot 4). 3-NN: `wait`, `wait`, `replace_battery`, więc `wait`.
- Po standaryzacji najbliżej są roboty 3, 1, 6. 1-NN: `replace_battery` (robot 3). 3-NN: `replace_battery`, `wait`, `wait`, więc `wait`.
<!-- /generated -->

W jednostkach pomiaru o odległości decyduje czas ładowania, bo różni się o minuty, a napięcie o dziesiąte części wolta. Robot 4 ładuje się 67 minut, prawie tyle co nowy robot (66), więc jest najbliżej, choć ma zdrowe napięcie 25,3 V. Po standaryzacji różnica napięcia 1 V to dwa odchylenia i liczy się tak samo jak różnica 20 minut ładowania. Najbliżej jest wtedy robot 3 z niskim napięciem: (24,3 − 25) / 0,5 = −1,4 i (24,45 − 25) / 0,5 = −1,1, więc różnica wynosi 0,3; czas ładowania daje (66 − 61) / 10 = 0,5 i (61 − 61) / 10 = 0, więc różnica 0,5. Odległość to √(0,3² + 0,5²) = √0,34 ≈ 0,583. 1-NN wybiera więc wymianę baterii. Kolejni dwaj sąsiedzi, roboty 1 i 6, są sprawni, więc 3-NN wybiera `wait` dwoma głosami do jednego. Liczba sąsiadów zmienia odpowiedź tak samo jak jednostki.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `nearest` sortuje przez `sorted` z kluczem odległości, który jest stabilny i nie zmienia listy wejściowej. `knn_classify` liczy głosy w słowniku, a potem przechodzi po sąsiadach od najbliższego i zwraca pierwszą etykietę z największą liczbą głosów. `feature_stats` dzieli przez *n*.

Alternatywy:

- [nearest_with_heapq.py](alternatives/nearest_with_heapq.py) bierze *k* najbliższych przez `heapq.nsmallest`. Ta funkcja z kluczem działa jak `sorted(...)[:k]`, więc zachowuje kolejność przy równych odległościach, a nie sortuje całej listy;
- [knn_with_counter.py](alternatives/knn_with_counter.py) liczy głosy przez `collections.Counter`. `most_common` przy remisie zwraca etykietę policzoną najwcześniej, a sąsiedzi idą od najbliższego, więc wynik jest ten sam.

## Pytania kontrolne

### 1. Jednostki i statystyki

Bez standaryzacji różnica 35 minut ładowania waży w odległości tyle co różnica 35 V, czyli przytłacza różnicę napięcia, która wynosi około 1 V. kNN patrzy wtedy prawie tylko na czas ładowania i temperaturę, a zużytej baterii prawie nie widzi. Statystyki liczymy z dziennika uczącego, bo to on jest „wiedzą” modelu: nowy robot ma być opisany w tej samej skali co roboty, z którymi go porównujemy. Jeden robot nie ma sensownej średniej ani odchylenia, a statystyki liczone ze zbioru testowego oznaczałyby, że przy uczeniu podglądamy dane, na których mamy się sprawdzić.

Dobra odpowiedź zawiera:

- że cecha o dużej jednostce dominuje w odległości;
- że nowe roboty standaryzuje się statystykami z danych uczących.

### 2. Większe *k* a rzadkie usterki

Zepsutych robotów jest mało (około 17% dziennika uczącego), a każda usterka z osobna jest jeszcze rzadsza. Wokół zepsutego robota w przestrzeni cech prawie zawsze jest sporo sprawnych robotów, bo zdrowe roboty zajmują całą przestrzeń. Przy *k* = 1 decyduje jeden najbliższy, który bywa robotem z tą samą usterką. Przy *k* = 51 głosuje 51 robotów i sprawne przegłosowują rzadką usterkę. Ogólna trafność prawie się nie zmienia, bo pomyłek na sprawnych robotach ubywa (z 44 do 6 na 838), a na zepsutych przybywa (z 59 do 84 na 162). Suma pomyłek nawet maleje, ze 103 do 90.

Dobra odpowiedź zawiera:

- że w głosowaniu wygrywa częsta etykieta, gdy sąsiadów jest dużo;
- że ogólna trafność zależy głównie od sprawnych robotów i może ukryć ten efekt.

### 3. Brak fazy uczenia

kNN płaci przy każdym pytaniu: żeby sklasyfikować jednego robota, liczy odległość do każdego robota w dzienniku, czyli 2000 odległości przy 2000 robotach i 2 miliony przy 2 milionach, a do tego sortowanie. Model, który podczas uczenia zamienia dane w kilka liczb (jak naiwny Bayes z lekcji 6.6 albo perceptron z lekcji 7.3), odpowiada w czasie niezależnym od liczby przykładów. kNN musi też przechowywać cały dziennik.

Dobra odpowiedź zawiera:

- że koszt przenosi się z uczenia na pytanie: *n* odległości na robota;
- liczby: 2000 i 2 000 000.

### 4. 92% to nie wszystko

Trzeba wiedzieć, jak klasyfikator radzi sobie z zepsutymi robotami, bo pomyłki na nich kosztują najwięcej, a ogólna trafność prawie ich nie widzi (16% robotów). Przydaje się macierz pomyłek: które naprawy myli z którymi. Warto znać koszty pomyłek (przestój robota, niepotrzebna naprawa), sprawdzić klasyfikator na danych z tego samego magazynu i z tego samego okresu co nowe roboty oraz wiedzieć, kto przegląda jego podpowiedzi.

Dobra odpowiedź zawiera:

- trafność na zepsutych robotach albo na każdej etykiecie osobno;
- koszty pomyłek albo sprawdzenie na danych podobnych do tych, na których klasyfikator będzie działał.

### 5. Błędne etykiety

Przy *k* = 1 odpowiedzią jest etykieta jednego robota. Jeśli ten robot ma błędną etykietę, odpowiedź też jest błędna, a wokół każdego źle opisanego robota powstaje wysepka błędnych odpowiedzi. Większe *k* rozmywa pojedyncze błędy, bo głosuje wielu sąsiadów (lekcja 7.2 mierzy to wprost). Klasyfikator tylko podpowiada. Za decyzję odpowiada serwis, który go wdrożył i który powinien sprawdzać jakość dziennika, mierzyć pomyłki i pozwolić mechanikowi odrzucić podpowiedź.

Dobra odpowiedź zawiera:

- że 1-NN powtarza błędne etykiety, a większe *k* je łagodzi;
- że odpowiedzialność ponoszą ludzie, którzy używają klasyfikatora, a dane trzeba sprawdzać.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, etykiety w dzienniku uczącym | `wait` 1668, `replace_battery` 87, `repair_charger` 25, `reduce_load` 203, `full_service` 17 |
| Eksperyment 1, etykiety w dzienniku testowym | `wait` 838, `replace_battery` 39, `repair_charger` 15, `reduce_load` 102, `full_service` 6 |
| Eksperyment 3, *k* = 1 / 3 / 15 / 51 / 101, po standaryzacji | 89,7% / 92,0% / 92,1% / 91,0% / 89,9% |
| Eksperyment 3, to samo na zepsutych robotach (162) | 63,6% / 60,5% / 58,6% / 48,1% / 38,9% |
| Eksperyment 3, *k* = 1 / 3 / 15 / 51 / 101, w jednostkach pomiaru | 85,0% / 88,2% / 88,6% / 89,0% / 87,9% |
| Eksperyment 3, to samo na zepsutych robotach | 39,5% / 38,9% / 35,8% / 35,2% / 27,2% |
| Eksperyment 3, „zawsze czekaj” | 83,8% |
| Eksperyment 4, możliwe odległości między robotami z lekcji 6.6 | 0, 1, √2, √3, 2 |
| Eksperyment 4, roboty testowe, dla których o 5 sąsiadach decyduje reguła remisów | 1000 z 1000 |
| Eksperyment 5, bez `motor_temp`, *k* = 15 | 88,7%; na zepsutych robotach 40,1%; najwięcej pomyłek przy `reduce_load` (67) |
| Czas notebooka | ok. 12 s na wersję językową |

Bez temperatury silnika kNN prawie nie rozpoznaje przeciążenia, bo została mu tylko prędkość, a wolno jeżdżą też roboty z usterką zasilania. Ogólna trafność spada niewiele, bo przeciążonych robotów jest 10%, a na zepsutych robotach spada z 58,6% do 40,1%.
