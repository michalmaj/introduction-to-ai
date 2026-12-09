[English](answers.md) | **Polski**

# Lekcja 7.5 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/05_decision_trees/README.pl.md).

## Część A

```python
ENTROPY_ROOT = 1.5
GAIN_TEMP = 0.549
GAIN_VOLTAGE = 0.811
BEST_FEATURE = "voltage"
```

<!-- generated:split-table example=split_exercise lang=pl -->
| Robot | `motor_temp` | `voltage` | Etykieta |
|---|---|---|---|
| 1 | 45 | 25,2 | `wait` |
| 2 | 62 | 25 | `reduce_load` |
| 3 | 48 | 24 | `replace_battery` |
| 4 | 64 | 25,1 | `reduce_load` |
| 5 | 44 | 25,3 | `wait` |
| 6 | 50 | 24,1 | `replace_battery` |
| 7 | 47 | 25 | `wait` |
| 8 | 63 | 24,9 | `wait` |

Podziały do porównania: `motor_temp` ≤ 56 i `voltage` ≤ 24,5.

W węźle jest 8 robotów: `wait` 4, `reduce_load` 2, `replace_battery` 2. H = −(4/8 · log₂ 4/8 + 2/8 · log₂ 2/8 + 2/8 · log₂ 2/8) = 1,5.

| Podział | Lewa strona (≤) | H lewej | Prawa strona (>) | H prawej | Średnia ważona | Zysk |
|---|---|---|---|---|---|---|
| `motor_temp` ≤ 56 | `wait` 3, `replace_battery` 2 | ≈ 0,971 | `reduce_load` 2, `wait` 1 | ≈ 0,9183 | 5/8 · 0,971 + 3/8 · 0,9183 ≈ 0,9512 | ≈ 0,5488 |
| `voltage` ≤ 24,5 | `replace_battery` 2 | 0 | `wait` 4, `reduce_load` 2 | ≈ 0,9183 | 2/8 · 0 + 6/8 · 0,9183 ≈ 0,6887 | ≈ 0,8113 |

Większy zysk ma podział `voltage` ≤ 24,5.
<!-- /generated -->

Połowa robotów ma `wait`, a po ćwierci `reduce_load` i `replace_battery`, więc entropia to 0,5 · 1 + 2 · 0,25 · 2 = 1,5 bita. Pytanie o napięcie wydziela czysto oba roboty z zużytą baterią, a w drugiej części zostają tylko `wait` i `reduce_load`. Pytanie o temperaturę zostawia obie części wymieszane: po lewej baterie z `wait`, a po prawej robot 8 (63 °C, `wait`) trafia do dwóch przeciążonych. Dlatego napięcie wygrywa, 0,811 wobec 0,549.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `entropy` liczy etykiety w słowniku. `information_gain` buduje listy etykiet obu stron. `best_split` dla każdego pomiaru bierze posortowany zbiór wartości i sprawdza połowy między sąsiadami, a najlepszą trójkę zmienia tylko przy ściśle większym zysku. `build_tree` najpierw sprawdza warunki liścia, a pomocnicza funkcja `majority` szuka najczęstszej etykiety, przechodząc po etykietach w kolejności przykładów.

Alternatywy:

- [entropy_with_counter.py](alternatives/entropy_with_counter.py) liczy etykiety przez `collections.Counter`;
- [best_split_by_sorting.py](alternatives/best_split_by_sorting.py) sortuje przykłady po pomiarze i przesuwa je kolejno z prawej strony na lewą, aktualizując liczności etykiet, zamiast liczyć entropię od nowa dla każdego progu.

## Pytania kontrolne

### 1. Mała entropia dziennika

83% robotów ma `wait`, a pozostałe cztery naprawy dzielą między siebie 17%. Etykietę łatwo więc zgadnąć: najczęściej to `wait`, i entropia, czyli średnia liczba pytań „tak albo nie” potrzebna do poznania etykiety, jest mała, 0,888 bita. Gdyby pięć napraw było równie częstych, entropia byłaby największa możliwa dla pięciu etykiet: log₂ 5 ≈ 2,32 bita.

Dobra odpowiedź zawiera:

- że entropia zależy od udziałów etykiet, a nie od ich liczby, i dominacja `wait` ją obniża;
- log₂ 5 ≈ 2,32 bita dla pięciu równych udziałów.

### 2. Podział na dwa liście `wait`

W tym węźle jest 226 robotów: 215 `wait`, 7 `replace_battery` i 4 `reduce_load`. Pytanie `speed <= 1.385` odsyła w lewo 37 robotów, wśród nich 9 z 11 zepsutych, a w prawo 189 robotów, z których tylko 2 są zepsute. Po obu stronach większość ma `wait`, więc liście są takie same, ale etykiety po podziale są mniej wymieszane: ważona entropia spada z 0,327 do 0,247 bita, a zysk to 0,080 bita. Algorytm patrzy na zysk, a nie na to, czy zmienia się odpowiedź. Przy większej głębokości lewa grupa, w której zepsuty jest co czwarty robot, mogłaby zostać podzielona dalej.

Dobra odpowiedź zawiera:

- że zysk mierzy uporządkowanie etykiet, a nie zmianę większości;
- że podział skupia usterki po jednej stronie, co może się przydać głębiej.

### 3. Pełne drzewo a drzewo o głębokości 6

Pełne drzewo dzieli roboty, aż każdy liść jest czysty, więc wydziela też roboty z szumem w pomiarach i nietypowe przypadki. Na dzienniku uczącym trafia w 100%, ale te wąskie liście nie mówią nic o nowych robotach i trafność testowa spada do 89,5%. Drzewo o głębokości 6 ma 44 liście zamiast 182 i opisuje tylko powtarzalne wzorce. Uczciwie głębokość wybiera się walidacją, jak *k* w lekcji 7.2: dziennik uczący dzieli się na część do uczenia i część walidacyjną (albo stosuje walidację krzyżową), wybiera głębokość z najlepszą trafnością walidacyjną, a roboty testowe ogląda się raz, na końcu.

Dobra odpowiedź zawiera:

- przeuczenie: głębokie drzewo zapamiętuje szum z dziennika;
- wybór głębokości na zbiorze walidacyjnym albo walidacją krzyżową, nie na robotach testowych.

### 4. Drzewo, kNN i technik

Drzewo daje reguły, które technik może przeczytać, sprawdzić i poprawić. Każda odpowiedź ma uzasadnienie: ścieżkę od korzenia do liścia. kNN mówi tylko, że podobne roboty miały taką naprawę, i potrzebuje całego dziennika przy każdej odpowiedzi. Drzewo nie wymaga też standaryzacji pomiarów. Za to kNN trafia nieco częściej (92,1% wobec 91,5%, 12 wobec 15 sprawnych robotów wysłanych do naprawy), a żadne z nich nie zna dobrze pełnego serwisu. Rozsądny wybór to drzewo uzupełnione regułą technika o pełnym serwisie: zachowuje czytelność i łapie rzadki przypadek, którego dane nie nauczyły. Można też wybrać kNN tam, gdzie liczy się tylko trafność, a wyjaśnienie nie jest potrzebne.

Dobra odpowiedź zawiera:

- czytelność i możliwość sprawdzenia drzewa wobec niewiele lepszej trafności kNN;
- uzasadniony wybór, np. drzewo z ręczną regułą dla rzadkiego przypadku.

### 5. XOR i zachłanne budowanie

Dla czterech punktów XOR każdy podział (`x₁ ≤ 0,5` albo `x₂ ≤ 0,5`) daje dwie części z jedną etykietą 0 i jedną 1. Entropia każdej części to 1 bit, tyle samo co całości, więc zysk jest równy 0. `best_split` zwraca `None`, a `build_tree` z dowolnym limitem głębokości zwraca jeden liść: przy remisie 2 : 2 z etykietą, która pierwsza pojawia się w danych. Tymczasem drzewo o głębokości 2 rozdziela XOR bezbłędnie, jeśli pierwsze pytanie wybierze się mimo zerowego zysku. Zachłanne budowanie patrzy tylko jeden krok naprzód i nie widzi, że pytanie bez zysku teraz pozwala na dobre pytania później.

Dobra odpowiedź zawiera:

- że zysk każdego pojedynczego podziału jest 0, więc wynikiem jest jeden liść;
- że zachłanność nie widzi korzyści z podziału, która ujawnia się dopiero głębiej.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Dane | 2000 robotów uczących (1668 `wait`, 203 `reduce_load`, 87 `replace_battery`, 25 `repair_charger`, 17 `full_service`), 1000 testowych (838 `wait`) |
| Entropia etykiet | 300 robotów: 0,9013 bita; cały dziennik: 0,8876 bita |
| Eksperyment 1, pierwsze pytanie (300 robotów) | `motor_temp <= 54.85`, zysk 0,2317 bita; drzewo o głębokości 3 to samo co z `fast_build_tree` |
| Eksperyment 2, głębokość 1 / 2 / 3 / 4 / 5 / 6 | liście 2 / 4 / 8 / 14 / 26 / 44; uczące 88,4 / 88,9 / 91,5 / 91,8 / 93,1 / 94,3%; testowe 88,0 / 87,1 / 88,9 / 88,9 / 90,8 / 91,5%; zepsute 32,1 / 22,2 / 38,3 / 40,1 / 53,1 / 56,8% |
| Eksperyment 2, głębokość 8 / 10 / 15 / 30 | liście 93 / 136 / 180 / 182; uczące 96,2 / 98,0 / 99,9 / 100,0%; testowe 91,1 / 90,0 / 89,6 / 89,5%; zepsute 64,8 / 63,6 / 64,8 / 64,8% |
| Eksperyment 3, drzewo o głębokości 3 z całego dziennika | 4 reguły; wnioskowanie w przód daje tę samą naprawę co drzewo dla każdego robota testowego |
| Eksperyment 4, drzewo o głębokości 6 | trafność 91,5%, zepsute 56,8%, 15 sprawnych wysłanych, `full_service` 1 z 6 |
| Eksperyment 4, technik | trafność 88,7%, zepsute 51,9%, 35 sprawnych wysłanych, `full_service` 5 z 6 |
| Eksperyment 4, kNN, *k* = 15 | trafność 92,1%, zepsute 58,6%, 12 sprawnych wysłanych, `full_service` 0 z 6 |
| Eksperyment 5, bez `motor_temp`, głębokość 4 | trafność 88,8%, zepsute 50,0%, 31 sprawnych wysłanych |
| Czas notebooka | ok. 12 s na wersję językową |

Wynik eksperymentu 5 może zaskoczyć. Bez temperatury silnika drzewo o głębokości 4 ma prawie tę samą trafność co ze wszystkimi pomiarami (88,8% wobec 88,9%), a zepsutych robotów rozpoznaje nawet więcej (50,0% wobec 40,1%). Pierwsze pytanie dotyczy wtedy prędkości, a pytania o czas ładowania w głębszych węzłach wyłapują 10 z 15 usterek ładowarki, których drzewo z temperaturą nie rozpoznaje wcale. Za to do naprawy trafia 31 sprawnych robotów zamiast 14. W płytkim drzewie wybór pomiarów decyduje więc głównie o tym, na które usterki wystarczy pytań.
