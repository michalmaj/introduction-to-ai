[English](README.md) | **Polski**

# Lekcja 7.1 — Uczenie z danych i kNN

**Core** · Wymagania: 5.3 Wnioskowanie wstecz i system ekspertowy (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odróżnisz wiedzę wpisaną ręcznie od wiedzy wyuczonej z danych i opiszesz uczenie nadzorowane, nienadzorowane i ze wzmocnieniem;
- nazwiesz przykłady, cechy i etykiety oraz wyjaśnisz, po co osobny zbiór testowy;
- zaimplementujesz od zera metodę *k* najbliższych sąsiadów (kNN);
- wyjaśnisz, dlaczego cechy mierzone w różnych jednostkach trzeba standaryzować;
- porównasz trafność klasyfikatora z regułą „zawsze czekaj” i sprawdzisz ją osobno na zepsutych robotach.

## Problem

System ekspertowy z lekcji 5.3 doradzał naprawę, bo ktoś wpisał mu reguły: „jeśli świeci czerwona lampka i ładowanie trwa długo, to zasilanie jest uszkodzone”. Tak zdobyta wiedza ma zalety: system umie wyjaśnić, dlaczego coś doradza. Ma też wadę, którą Edward Feigenbaum nazwał wąskim gardłem pozyskiwania wiedzy. Ekspert musi znaleźć czas, umieć ubrać swoje doświadczenie w reguły i poprawiać je przy każdej zmianie floty. Często nie potrafi powiedzieć, od jakiej temperatury silnik jest „gorący”.

Serwis magazynu ma za to dziennik. Przy każdym obsłużonym robocie zapisano cztery pomiary i naprawę, która okazała się właściwa:

| Pomiar | Nazwa w kodzie | Jednostka |
|---|---|---|
| napięcie baterii | `voltage` | V |
| czas ładowania do pełna | `charge_minutes` | min |
| prędkość jazdy z ładunkiem | `speed` | m/s |
| temperatura silnika | `motor_temp` | °C |

Etykieta to jedna z pięciu napraw: `wait` (robot jest sprawny, nic nie rób), `replace_battery` (wymień baterię), `repair_charger` (napraw ładowarkę), `reduce_load` (zmniejsz ładunek, bo silnik jest przeciążony) albo `full_service` (pełny serwis przy dwóch usterkach lub więcej). W dzienniku uczącym jest 2000 robotów, a w testowym 1000 innych. Średnie pomiary robotów z każdą etykietą w dzienniku uczącym:

| Etykieta | Robotów | `voltage` | `charge_minutes` | `speed` | `motor_temp` |
|---|---|---|---|---|---|
| `wait` | 1668 | 25,08 | 60,1 | 1,50 | 45,1 |
| `replace_battery` | 87 | 24,05 | 72,5 | 1,34 | 45,6 |
| `repair_charger` | 25 | 24,99 | 95,5 | 1,37 | 45,6 |
| `reduce_load` | 203 | 25,04 | 59,9 | 1,33 | 60,9 |
| `full_service` | 17 | 24,15 | 74,9 | 1,21 | 57,8 |

Średnie wyglądają czytelnie, ale pojedyncze roboty się rozrzucają: zdrowy robot bywa ciepły, a robot ze zużytą baterią czasem ma przyzwoite napięcie. Czy z takiego dziennika da się nauczyć podpowiadać naprawę nowemu robotowi?

Roboty w dzienniku wylosowano z modelu usterek, żeby dało się sprawdzać wyniki. Jeśli robiłeś moduł 6, to ta sama sieć diagnostyki co w lekcji 6.2 i te same etykiety co w lekcji 6.6. Tam robot miał cztery objawy „tak albo nie”, a tutaj ma cztery zmierzone liczby.

## Intuicja

Jeśli pomiary nowego robota są bardzo podobne do pomiarów robotów, którym trzeba było wymienić baterię, to pewnie i jemu trzeba. Metoda *k* najbliższych sąsiadów robi dokładnie to: znajduje w dzienniku *k* robotów najbardziej podobnych do nowego i pozwala im zagłosować. Nie układa żadnych reguł. Cała jej „wiedza” to sam dziennik.

## Uczenie z danych

Program **uczy się**, gdy jego działanie poprawia się dzięki danym, a nie dlatego, że ktoś zmienił mu kod. Wyróżnia się trzy rodzaje uczenia:

- **nadzorowane:** dane to przykłady z odpowiedziami. Gdy odpowiedź to jedna z kilku kategorii, zadanie nazywa się **klasyfikacją** (nasza naprawa). Gdy odpowiedź to liczba, mówimy o **regresji** (lekcja 7.6: zużycie energii na trasie);
- **nienadzorowane:** dane nie mają odpowiedzi, a program szuka w nich struktury, na przykład grup podobnych przykładów (lekcja 7.4);
- **ze wzmocnieniem:** agent działa w środowisku i uczy się z nagród i kar, które dostaje za swoje działania ([moduł 8](../../08_reinforcement_learning/README.pl.md)).

Słownik tej lekcji:

- **przykład:** jeden robot z dziennika;
- **cechy:** to, co o nim wiemy przed decyzją, tutaj cztery pomiary;
- **etykieta:** poprawna odpowiedź, tutaj właściwa naprawa;
- **zbiór uczący:** przykłady, z których uczy się model;
- **zbiór testowy:** przykłady odłożone na bok i użyte tylko do oceny.

Po co osobny zbiór testowy? Model ocenia się po to, żeby wiedzieć, jak poradzi sobie z robotami, których jeszcze nie widział. Na robotach, z których się uczył, może wypaść dużo lepiej, niż wypadnie naprawdę. W lekcji 7.2 zobaczysz, że kNN z *k* = 1 trafia na dzienniku uczącym w 100% robotów, a na testowym w 89,7%.

## Metoda *k* najbliższych sąsiadów

Robot to punkt w przestrzeni cech. Dla dwóch robotów *a* i *b* z cechami *a*<sub>1</sub>, …, *a*<sub>*d*</sub> i *b*<sub>1</sub>, …, *b*<sub>*d*</sub> **odległość euklidesowa** to

$$d(a, b) = \sqrt{\sum_{i=1}^{d} (a_i - b_i)^2}.$$

Przy dwóch cechach to zwykła odległość na płaszczyźnie, z twierdzenia Pitagorasa.

Żeby sklasyfikować nowego robota *q*, kNN:

1. liczy odległość od *q* do każdego robota w dzienniku;
2. bierze *k* robotów o najmniejszej odległości: **sąsiadów**;
3. zwraca etykietę, która wśród sąsiadów występuje najczęściej.

Potrzebne są dwie reguły remisów, bo inaczej dwie poprawne implementacje mogłyby odpowiadać różnie:

- dwa roboty w tej samej odległości zachowują kolejność, jaką mają w dzienniku;
- gdy kilka etykiet ma po równo najwięcej głosów, wygrywa ta spośród nich, której sąsiad stoi najbliżej. Etykiety z mniejszą liczbą głosów nie biorą udziału w tym rozstrzygnięciu.

Nie ma tu osobnej fazy uczenia. „Nauczenie się” to zapamiętanie dziennika, a cała praca odbywa się przy pytaniu: dla każdego nowego robota trzeba policzyć odległość do każdego z *n* robotów w dzienniku. Dlatego kNN nazywa się metodą leniwą.

### Pseudokod

```
funkcja NEAREST(przykłady, q, k):
    jeśli k < 1 albo k > liczba przykładów: zgłoś błąd
    posortuj przykłady według d(cechy, q), stabilnie (równe odległości w kolejności danych)
    zwróć pierwsze k

funkcja KNN-CLASSIFY(przykłady, q, k):
    sąsiedzi ← NEAREST(przykłady, q, k)
    głosy ← liczba sąsiadów z każdą etykietą
    m ← największa liczba głosów
    zwróć etykietę pierwszego sąsiada (najbliższego), którego etykieta ma m głosów
```

Python sortuje stabilnie, więc `sorted(..., key=...)` od razu daje kolejność wymaganą przy równych odległościach.

## Standaryzacja cech

Spójrz na tabelę średnich. Zdrowego robota od robota ze zużytą baterią dzieli około 1 V napięcia, a robota z zepsutą ładowarką od zdrowego około 35 minut ładowania. W odległości euklidesowej różnica 35 minut waży tyle co różnica 35 V, czyli zupełnie przytłacza napięcie. Podobnie temperatura (dziesiątki stopni) przytłacza prędkość (dziesiąte części m/s). kNN w surowych jednostkach patrzy więc głównie na czas ładowania i temperaturę.

Rozwiązaniem jest **standaryzacja**: każdą cechę zamieniamy na liczbę odchyleń standardowych od średniej,

$$z = \frac{x - \bar{x}}{s},$$

gdzie *x̄* i *s* to średnia i odchylenie standardowe tej cechy w dzienniku uczącym. Po standaryzacji każda cecha ma średnią 0 i odchylenie 1, więc żadna nie dominuje tylko dlatego, że ma dużą jednostkę.

Dwie zasady:

- średnie i odchylenia liczymy **z dziennika uczącego** i tymi samymi liczbami standaryzujemy nowe roboty. Nowy robot nie ma „swojej” średniej, a robotów testowych nie wolno podglądać przy uczeniu;
- cecha o odchyleniu 0 ma u wszystkich robotów tę samą wartość, więc nic nie mówi. Po standaryzacji dostaje 0 zamiast dzielenia przez zero.

Odchylenie standardowe liczy się czasem z dzieleniem przez *n*, a czasem przez *n* − 1 (tak jak na statystyce, przy szacowaniu z próby). Przy tysiącach robotów różnica jest nieistotna, a testy przyjmują obie wersje.

Na robotach testowych standaryzacja daje wyraźną różnicę: przy *k* = 15 trafność rośnie z 88,6% do 92,1%, a trafność na zepsutych robotach z 35,8% do 58,6% (eksperyment 3).

## Granica decyzyjna

Gdy klasyfikator ma tylko dwie cechy, można pokolorować płaszczyznę według tego, którą etykietę wybrałby dla robota w danym punkcie. Linie, na których kolor się zmienia, to **granica decyzyjna**. Przy *k* = 1 granica wije się wokół pojedynczych robotów, także tych nietypowych. Przy większym *k* jest gładsza, bo o każdym punkcie decyduje więcej sąsiadów. Zobaczysz to w eksperymencie 2.

## Trafność i częstość bazowa

**Trafność** to odsetek robotów testowych, którym klasyfikator dał właściwą etykietę. Przy *k* = 15 kNN na standaryzowanych pomiarach trafia w 92,1% robotów. Reguła „zawsze czekaj”, która nic nie liczy, trafia w 83,8%, bo tyle robotów testowych jest sprawnych. Trafność trzeba więc zawsze porównać z najczęstszą etykietą.

Dla serwisu ważniejsze są zepsute roboty. W zbiorze testowym jest ich 162, a kNN z *k* = 15 rozpoznaje 58,6% z nich. Większe *k* nie zawsze pomaga: rzadkie usterki giną w głosowaniu, bo wokół każdego robota jest dużo sprawnych sąsiadów. Przy *k* = 101 ogólna trafność wynosi jeszcze 89,9%, ale na zepsutych robotach tylko 38,9%.

Jeśli robiłeś lekcję 6.6: naiwny klasyfikator Bayesa na czterech objawach „tak albo nie” trafiał w 90,6% robotów i rozpoznawał 46,5% zepsutych. Dokładniejsze pomiary pomagają, ale nie usuwają problemu rzadkich usterek.

## Ograniczenia

- **Co znaczy „podobny”.** Odległość euklidesowa traktuje wszystkie standaryzowane cechy jednakowo. Cecha bez związku z usterkami dokłada do odległości sam szum, a kNN nie umie jej zignorować (lekcja 7.2).
- **Koszt pytania.** Każda odpowiedź to *n* odległości. Przy milionach robotów potrzebne są struktury danych, które szukają sąsiadów szybciej, albo inny model.
- **Dane.** Nasze roboty wylosowano z modelu. W prawdziwym dzienniku pomiary bywają błędne lub puste, a etykieta „właściwa naprawa” to czyjaś ocena, która też może być zła.
- **Wyjaśnienie.** System ekspertowy z lekcji 5.3 odpowiadał na pytanie „dlaczego?” łańcuchem reguł. kNN może tylko wskazać sąsiadów: „te roboty były podobne i im pomogła wymiana baterii”. Czasem to wystarcza, czasem nie.

## Prześledź ręcznie

### Przykład rozwiązany: temperatura i prędkość

Sześć robotów z dziennika z dwoma pomiarami, temperaturą silnika i prędkością, oraz nowy robot o temperaturze 58 °C, który jedzie z prędkością 1,3 m/s. Średnie i odchylenia to zaokrąglone wartości z dziennika uczącego.

<!-- generated:knn-table example=knn_worked lang=pl -->
Roboty z dziennika i nowy robot:

| Robot | `motor_temp` | `speed` | Etykieta |
|---|---|---|---|
| 1 | 57 | 1,52 | `wait` |
| 2 | 61,5 | 1,31 | `reduce_load` |
| 3 | 44 | 1,49 | `wait` |
| 4 | 55 | 1,28 | `reduce_load` |
| 5 | 60 | 1,55 | `wait` |
| 6 | 47 | 1,33 | `wait` |
| nowy | 58 | 1,3 | ? |

Średnie z dziennika: `motor_temp` 47, `speed` 1,47. Odchylenia standardowe: `motor_temp` 8, `speed` 0,12.

Standaryzacja zamienia wartość *x* na (*x* − średnia) / odchylenie. Nowy robot: `motor_temp` (58 − 47) / 8 = 1,375, `speed` (1,3 − 1,47) / 0,12 ≈ −1,4167.

| Robot | `motor_temp` po standaryzacji | `speed` po standaryzacji | Odległość w jednostkach pomiaru | Odległość po standaryzacji |
|---|---|---|---|---|
| 1 | 1,25 | ≈ 0,4167 | ≈ 1,0239 | ≈ 1,8376 |
| 2 | 1,8125 | ≈ −1,3333 | ≈ 3,5 | ≈ 0,4454 |
| 3 | −0,375 | ≈ 0,1667 | ≈ 14,0013 | ≈ 2,36 |
| 4 | 1 | ≈ −1,5833 | ≈ 3,0001 | ≈ 0,4104 |
| 5 | 1,625 | ≈ 0,6667 | ≈ 2,0156 | ≈ 2,0983 |
| 6 | 0 | ≈ −1,1667 | ≈ 11 | ≈ 1,3975 |

- W jednostkach pomiaru najbliżej są roboty 1, 5, 4. 1-NN: `wait` (robot 1). 3-NN: `wait`, `wait`, `reduce_load`, więc `wait`.
- Po standaryzacji najbliżej są roboty 4, 2, 6. 1-NN: `reduce_load` (robot 4). 3-NN: `reduce_load`, `reduce_load`, `wait`, więc `reduce_load`.
<!-- /generated -->

W jednostkach pomiaru różnice temperatur liczą się w stopniach, a różnice prędkości w setnych częściach m/s, więc o odległości decyduje prawie wyłącznie temperatura. Najbliższy jest robot 1, który ma prawie tę samą temperaturę, choć jedzie szybko, jak sprawny robot. Po standaryzacji różnica prędkości 0,22 m/s okazuje się duża (prawie dwa odchylenia), a najbliżej są roboty 4 i 2: ciepłe i wolne, czyli przeciążone. Zmiana jednostek zmieniła odpowiedź.

### Twoja kolej

Sześć innych robotów, tym razem z napięciem baterii i czasem ładowania, oraz nowy robot:

<!-- generated:knn-table example=knn_exercise lang=pl show=inputs -->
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
<!-- /generated -->

Wpisz w `task.py`:

- `NEAREST_RAW`: numer robota najbliższego w jednostkach pomiaru;
- `NEAREST_SCALED`: numer robota najbliższego po standaryzacji;
- `SCALED_DISTANCE_TO_3`: odległość nowego robota od robota 3 po standaryzacji;
- `LABEL_1NN` i `LABEL_3NN`: etykiety, które po standaryzacji wybierają 1-NN i 3-NN.

## Własności

| | kNN |
|---|---|
| Model | cały dziennik uczący |
| Uczenie | brak: zapamiętanie przykładów (i statystyk do standaryzacji) |
| Klasyfikacja | *n* odległości i sortowanie, O(*n* log *n*) działań na robota |
| Parametr | *k*: małe dopasowuje się do pojedynczych robotów, duże wygładza i gubi rzadkie etykiety |
| Skala cech | decyduje o wyniku; cechy trzeba standaryzować |
| Remisy | równe odległości w kolejności danych; równe głosy dla etykiety bliższego sąsiada |

## Częste błędy

1. **Brak pierwiastka.** `distance` zwraca sumę kwadratów. Kolejność sąsiadów się nie zmienia, ale to już nie jest odległość: robot dwa razy dalej wychodzi cztery razy dalej.
2. **Dzielenie bez odjęcia średniej.** `standardize` liczy *x* / *s* zamiast (*x* − *x̄*) / *s*. Odległości między robotami są wtedy takie same, ale wartości nie są standaryzowane i nie da się ich porównać ze średnią.
3. **Najdalsze zamiast najbliższych.** `nearest` sortuje od największej odległości.
4. **Remisy w złej kolejności.** `nearest` przy równych odległościach stawia wcześniej robota, który w dzienniku jest dalej.
5. **Remis rozstrzygany nazwą.** `knn_classify` przy równej liczbie głosów wybiera etykietę pierwszą w alfabecie, a nie etykietę bliższego sąsiada.
6. **Sortowanie listy wywołującego.** `nearest` wywołuje `examples.sort(...)` i zmienia kolejność dziennika, który dostała. Kod, który z niego korzysta, dostaje potem inne dane.
7. **Etykieta najbliższego sąsiada przy każdym remisie.** `knn_classify` przy remisie od razu zwraca etykietę pierwszego sąsiada. Przy głosach 1 : 2 : 2 ta etykieta może w ogóle nie remisować: wygrać powinna jedna z dwóch etykiet z dwoma głosami.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Numery robotów wpisz jako liczby całkowite, odległość zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, a etykiety jako napisy, np. `"full_service"`. Testy przyjmują błąd odległości do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` pięć funkcji według pseudokodu:

- `distance(a, b)`: odległość euklidesowa;
- `feature_stats(examples)`: para (średnie, odchylenia standardowe) każdej cechy. Przy mniej niż dwóch przykładach funkcja zgłasza `ValueError`;
- `standardize(features, means, deviations)`: krotka (*x* − średnia) / odchylenie dla każdej cechy, z 0,0 tam, gdzie odchylenie jest równe 0;
- `nearest(examples, query, k)`: *k* przykładów najbliższych `query`, od najbliższego. Przy *k* spoza zakresu 1…`len(examples)` funkcja zgłasza `ValueError`;
- `knn_classify(examples, query, k)`: etykieta, która wśród *k* sąsiadów występuje najczęściej, z regułą remisów z pseudokodu.

Cechy to krotka liczb, a przykład to para (cechy, etykieta). Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `distance` na przykładach (w tym 3-4-5 i cztery cechy), dla tego samego punktu i w obie strony;
- `feature_stats` na trzech robotach i na 200 robotach z dziennika, w tym stałą cechę, z odchyleniem liczonym przez *n* albo *n* − 1, oraz błąd przy zbyt małej liczbie przykładów;
- `standardize`, w tym odchylenie 0;
- `nearest` dla kilku *k*, kolejność od najbliższego, kolejność przy równych odległościach i błąd przy złym *k*;
- `knn_classify` na przykładach i na 300 standaryzowanych robotach z dziennika dla *k* = 1, 5 i 15, porównane z wersją wzorcową, oraz remisy w głosowaniu, także taki, w którym najbliższy sąsiad ma etykietę spoza remisu;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/01_learning_from_data
```

Zacznij od `distance`, potem napisz `feature_stats` i `standardize`, a na końcu `nearest` i `knn_classify`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego w przykładzie rozwiązanym standaryzacja zmieniła najbliższego sąsiada.
- Potrafisz wyjaśnić, dlaczego trafność 92% trzeba porównać z 83,8% i sprawdzić osobno na zepsutych robotach.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu liczenia.** `sorted`, `heapq.nsmallest` i `collections.Counter` dają ten sam wynik. Testy przyjmują każdy sposób, który zachowuje reguły remisów.
- **Remisów odległości na prawdziwych danych.** Pomiary mają po kilka cyfr, więc dwa roboty w identycznej odległości od nowego zdarzają się w dzienniku bardzo rzadko. Regułę sprawdzają małe przykłady.
- **Skąd pochodzą statystyki.** `standardize` dostaje średnie i odchylenia jako argumenty, więc testy nie sprawdzą, czy policzyłeś je z dziennika uczącego. Tego musisz pilnować sam, np. w notebooku.
- **Tego, czy dane są dobre.** Dane pochodzą z modelu. Czy kNN byłby równie dobry na prawdziwym dzienniku, testy nie powiedzą.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym trafność różni się od użyteczności klasyfikatora.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Dziennik: ile robotów ma każdą etykietę i jak rozkładają się pomiary.
2. Granica decyzyjna na temperaturze i prędkości dla *k* = 1 i *k* = 15, w jednostkach pomiaru i po standaryzacji.
3. Trafność na robotach testowych w zależności od *k*, z standaryzacją i bez niej, ogólnie i na zepsutych robotach.
4. Objawy „tak albo nie”, jak w opcjonalnej lekcji 6.6: co się dzieje z odległościami.
5. Twoja kolej: kNN bez jednego z pomiarów.

## Pytania kontrolne

1. Zdrowego robota od robota ze zużytą baterią dzieli około 1 V napięcia, a robota z zepsutą ładowarką od zdrowego około 35 minut ładowania. Co dzieje się z odległością euklidesową bez standaryzacji? Dlaczego średnie i odchylenia liczymy z dziennika uczącego, a nie z nowego robota?
2. Przy *k* = 1 kNN rozpoznaje 63,6% zepsutych robotów testowych, a przy *k* = 51 tylko 48,1%, choć ogólna trafność prawie się nie zmienia (89,7% i 91,0%). Dlaczego większe *k* szkodzi rzadkim usterkom?
3. kNN nie ma fazy uczenia. Gdzie płaci za to cenę? Ile odległości trzeba policzyć, żeby sklasyfikować jednego robota przy dzienniku z 2000 robotów, a ile przy dzienniku z 2 milionów?
4. Klasyfikator trafia w 92% robotów, a reguła „zawsze czekaj” w 83,8%. Co jeszcze chcesz wiedzieć, zanim pozwolisz mu podpowiadać naprawy?
5. Etykiety w dzienniku wpisali mechanicy. Co stanie się z odpowiedziami kNN z *k* = 1, jeśli część etykiet jest błędna? Kto odpowiada za decyzję, gdy klasyfikator podpowie złą naprawę?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: distance i feature_stats</summary>

`distance`: `math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))`. W `feature_stats` najpierw sprawdź `len(examples) < 2`. Średnia cechy *i* to `sum(features[i] for features, _ in examples) / n`. Odchylenie to pierwiastek ze średniej kwadratów różnic od średniej.

</details>

<details>
<summary>Podpowiedź 2: nearest</summary>

Najpierw sprawdź `k`. Potem `sorted(examples, key=lambda example: distance(example[0], query))` i zwróć pierwsze `k` elementów. `sorted` tworzy nową listę i jest stabilne, więc przykłady w równej odległości zostają w swojej kolejności.

</details>

<details>
<summary>Podpowiedź 3: knn_classify</summary>

Policz głosy w słowniku `{etykieta: liczba}`. Znajdź największą liczbę głosów. Potem przejdź po sąsiadach od najbliższego i zwróć etykietę pierwszego, którego etykieta ma tę liczbę głosów.

</details>

## Co zapamiętać

- Uczenie nadzorowane uczy się z przykładów z odpowiedziami. Ocenia się je na przykładach, których model nie widział.
- kNN klasyfikuje nowego robota głosowaniem jego *k* najbliższych sąsiadów z dziennika. Nie ma fazy uczenia, płaci przy każdym pytaniu.
- Odległość zależy od jednostek. Cechy standaryzuje się statystykami z danych uczących.
- Trafność porównuje się z najczęstszą etykietą i sprawdza osobno na rzadkich etykietach.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/01_learning_from_data/](../../../solutions/07_machine_learning/01_learning_from_data/).
- Następna lekcja: [7.2 Generalizacja i przeuczenie](../02_generalization/README.pl.md). Jak dobrać *k* bez zaglądania do zbioru testowego i czy dziennik bije reguły technika.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 19.1 (rodzaje uczenia) i 19.7.1 (modele najbliższych sąsiadów).
- T. M. Mitchell, *Machine Learning*, McGraw-Hill, 1997, rozdz. 8 (uczenie oparte na przykładach, kNN).
- T. M. Cover, P. E. Hart, „Nearest neighbor pattern classification”, *IEEE Transactions on Information Theory* 13(1), 1967, s. 21–27.
- E. A. Feigenbaum, „The art of artificial intelligence: themes and case studies of knowledge engineering”, *Proceedings of IJCAI-77*, 1977, s. 1014–1029.
