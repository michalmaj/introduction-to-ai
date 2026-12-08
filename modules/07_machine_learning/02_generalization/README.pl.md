[English](README.md) | **Polski**

# Lekcja 7.2 — Generalizacja i przeuczenie

**Core** · Wymagania: 7.1 Uczenie z danych i kNN (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- odróżnisz błąd na danych uczących od błędu na nowych danych i rozpoznasz przeuczenie i niedouczenie;
- wyjaśnisz, jak *k* w kNN steruje złożonością modelu i jak na wynik wpływają błędne etykiety, zbędne cechy i ilość danych;
- dobierzesz parametr modelu walidacją krzyżową, bez zaglądania do zbioru testowego;
- odczytasz macierz pomyłek i policzysz trafność na zepsutych robotach;
- porównasz reguły technika, pisane ręcznie jak w module 5, z modelem wyuczonym z danych;
- zaimplementujesz trafność, macierz pomyłek, podział na części, walidację krzyżową i wybór *k*.

## Problem

W lekcji 7.1 kNN dawał na robotach testowych od 89,7% (*k* = 1) do 92,1% (*k* = 15). Kusi, żeby po prostu wybrać *k* z najlepszym wynikiem testowym. Wtedy jednak liczba 92,1% przestaje mówić prawdę: wybraliśmy ją spośród ośmiu prób, bo akurat wypadła najlepiej na tych 1000 robotach. Na kolejnych robotach będzie raczej gorzej. Zbiór testowy, którego użyto do wyboru, przestaje być testem.

Drugie pytanie wraca z modułu 5. Technik serwisu ma własne reguły, zapisane tak jak w lekcji 5.2. Czy dziennik i kNN dają coś więcej niż doświadczony człowiek? A co tracimy, zastępując reguły modelem?

## Intuicja

Student, który nauczył się na pamięć odpowiedzi do zeszłorocznych pytań, odpowie na nie bezbłędnie, a na nowe pytania niekoniecznie. Wynik na pytaniach, które znał, nic nie mówi o tym, co umie. kNN z *k* = 1 robi to samo: pamięta cały dziennik, więc każdy robot z dziennika jest swoim własnym najbliższym sąsiadem. Uczciwą ocenę daje tylko sprawdzian z pytań, których model nie widział.

## Błąd uczący i błąd testowy

**Generalizacja** to zdolność modelu do dobrych odpowiedzi na nowych przykładach. Mierzy się ją na danych, których model nie widział przy uczeniu. Trafność na danych uczących mówi tylko, jak dobrze model pasuje do tego, co już zna.

kNN na standaryzowanym dzienniku z lekcji 7.1:

| *k* | 1 | 3 | 15 | 51 | 101 |
|---|---|---|---|---|---|
| trafność na dzienniku uczącym | 100% | 95,2% | 92,6% | 91,0% | 89,9% |
| trafność na robotach testowych | 89,7% | 92,0% | 92,1% | 91,0% | 89,9% |

Przy *k* = 1 model jest **przeuczony** (*overfitting*): idealnie pasuje do danych uczących, łącznie z ich przypadkowymi szczegółami, a na nowych robotach wypada gorzej, niż mógłby. Przy bardzo dużym *k* jest **niedouczony** (*underfitting*): głosuje tak wielu sąsiadów, że model zbliża się do reguły „zawsze najczęstsza etykieta” i nie widzi nawet tego, co w danych naprawdę jest. Przy *k* = *n* odpowiadałby zawsze `wait`.

*k* steruje więc **złożonością** modelu. Małe *k* daje poszarpaną granicę decyzyjną, która dopasowuje się do pojedynczych robotów (eksperyment 2 lekcji 7.1). Duże *k* daje granicę gładką, która gubi małe grupy. Najlepszy wynik testowy leży pośrodku, a różnica między trafnością uczącą a testową mówi, jak bardzo model jest przeuczony.

## Co psuje generalizację

- **Błędne etykiety.** Jeśli mechanik pomylił się przy co ósmym robocie (w eksperymencie zmieniamy 243 etykiety, czyli 12% dziennika, na losowe), 1-NN powtarza każdą pomyłkę: wokół źle opisanego robota powstaje wysepka błędnych odpowiedzi. Trafność 1-NN spada z 89,7% do 79,7%, a kNN z *k* = 15 traci niewiele (91,7%), bo pojedynczy błąd zostaje przegłosowany.
- **Cechy bez znaczenia.** Cztery dodatkowe „pomiary”, które są czystym szumem, dokładają się do każdej odległości. Sąsiedzi stają się przypadkowi: przy *k* = 15 trafność spada z 92,1% do 90,9%. kNN nie umie sam uznać, że jakaś cecha nic nie mówi.
- **Za mało danych.** Przy 50 robotach uczących kNN z *k* = 15 prawie zawsze odpowiada `wait` (rozpoznaje 0,6% zepsutych robotów), bo w dzienniku jest średnio tylko 8 zepsutych robotów, a sąsiadów 15. Wraz z danymi rośnie i trafność, i to, jakie *k* opłaca się wybrać (krzywa uczenia, eksperyment 3).

## Walidacja

Do wyboru *k* potrzebujemy danych, których model nie widział przy uczeniu, ale które nie są zbiorem testowym. Najprostsze rozwiązanie to odłożyć część danych uczących jako **zbiór walidacyjny**: uczyć na reszcie, porównywać różne *k* na zbiorze walidacyjnym, a zbiór testowy otworzyć raz, na samym końcu, dla wybranego *k*.

Wynik na jednym zbiorze walidacyjnym zależy od tego, które roboty do niego trafiły. **Walidacja krzyżowa *k*-krotna** wykorzystuje dane lepiej. Dzieli dane uczące na *K* części (literą *K* oznaczamy tu liczbę części, żeby nie mylić jej z *k* sąsiadów). Każda część raz jest zbiorem walidacyjnym, a pozostałe *K* − 1 części są wtedy danymi uczącymi. Wynikiem jest średnia trafność z *K* takich prób. Każdy robot jest więc sprawdzany dokładnie raz, zawsze przez model, który go nie widział.

```mermaid
flowchart LR
    subgraph p1["podział 1"]
        direction TB
        a1["część 1: walidacja"]
        b1["części 2–5: uczenie"]
    end
    subgraph p2["podział 2"]
        direction TB
        a2["część 2: walidacja"]
        b2["części 1, 3–5: uczenie"]
    end
    subgraph p5["podział 5"]
        direction TB
        a5["część 5: walidacja"]
        b5["części 1–4: uczenie"]
    end
    p1 --> p2 -.-> p5
```

### Pseudokod

```
funkcja K-FOLD-SPLITS(n, K):
    jeśli K < 2 albo K > n: zgłoś błąd
    dla j = 0, …, K − 1:
        walidacja ← indeksy od ⌊j · n / K⌋ do ⌊(j + 1) · n / K⌋ − 1
        uczenie ← wszystkie pozostałe indeksy
    zwróć listę par (uczenie, walidacja)

funkcja CROSS-VALIDATE(przykłady, podziały, k, knn):
    dla każdego podziału (uczenie, walidacja):
        część ← przykłady o indeksach z uczenia, w ich kolejności
        odpowiedzi ← knn(część, cechy, k) dla każdego przykładu z walidacji
        wyniki ← wyniki + [trafność odpowiedzi na walidacji]
    zwróć średnią wyników

funkcja CHOOSE-K(przykłady, podziały, lista k, knn):
    zwróć k o największym CROSS-VALIDATE (przy remisie pierwsze z listy)
```

Części to kolejne bloki indeksów. Nasz dziennik jest zapisany w losowej kolejności, bo każdy robot był losowany niezależnie. Prawdziwe dane bywają uporządkowane (np. według daty), więc przed podziałem trzeba je przetasować.

Na dzienniku uczącym pięciokrotna walidacja krzyżowa daje średnią trafność 0,892 dla *k* = 1, 0,914 dla *k* = 5, 0,919 dla *k* = 15 i 0,903 dla *k* = 51. Wybiera więc *k* = 15. Dopiero teraz otwieramy zbiór testowy: 92,1%. Tym razem ta liczba jest uczciwą oceną, bo zbiór testowy nie brał udziału w wyborze. Krzywe testowe z lekcji 7.1 i z eksperymentów 1–3 tej lekcji służą tylko pokazaniu zjawisk. W prawdziwym projekcie byłyby krzywymi walidacyjnymi.

Jedno uproszczenie: w tej lekcji standaryzujemy cały dziennik uczący przed podziałem na części, więc średnie i odchylenia „widzą” też roboty walidacyjne. To mały przeciek informacji. W ścisłej wersji statystyki liczy się w każdym podziale osobno, tylko z części uczącej. Przy 1600 robotach w części uczącej różnica jest znikoma, ale przy małych danych bywa widoczna.

## Macierz pomyłek

Trafność to jedna liczba. **Macierz pomyłek** pokazuje, co z czym model myli: w wierszu jest prawdziwa etykieta, w kolumnie przewidziana, a w komórce liczba robotów. Na przekątnej leżą dobre odpowiedzi. Z macierzy od razu widać, że kNN z *k* = 15 najczęściej uznaje przeciążony robot za sprawny (36 razy na 102) i że nie rozpoznaje żadnego z 6 robotów testowych z `full_service`.

## Reguły technika a model z danych

Technik zapisał cztery obserwacje z progami i sześć reguł w formacie z lekcji 5.2 (plik `data/robots/technician.txt`):

```
voltage_low: voltage < 24.3
charging_long: charge_minutes > 85
motor_hot: motor_temp > 56
robot_slow: speed < 1.45

voltage_low => replace_battery
charging_long => repair_charger
motor_hot & robot_slow => reduce_load
replace_battery & repair_charger => full_service
replace_battery & reduce_load => full_service
repair_charger & reduce_load => full_service
```

Obserwacje, które są prawdziwe dla robota, trafiają do wnioskowania w przód z lekcji 5.2. Naprawą technika jest pierwsza wywnioskowana z listy `full_service`, `replace_battery`, `repair_charger`, `reduce_load`, a jeśli nie wywnioskował żadnej, `wait`. Na robotach testowych:

| | Reguły technika | kNN, *k* = 15 |
|---|---|---|
| trafność | 88,7% | 92,1% |
| zepsute roboty rozpoznane | 51,9% | 58,6% |
| sprawne roboty wysłane do naprawy | 35 z 838 | 12 z 838 |
| `repair_charger` rozpoznane | 11 z 15 | 8 z 15 |
| `reduce_load` rozpoznane | 47 z 102 | 66 z 102 |
| `full_service` rozpoznane | 5 z 6 | 0 z 6 |

Model z danych wygrywa ogólnie i przy przeciążeniach, gdzie progi technika są za ostre. Reguły wygrywają przy rzadkich usterkach: dla `full_service` w dzienniku jest tylko 17 robotów, więc wśród 15 sąsiadów prawie nigdy nie ma ich większości, a technik po prostu zapisał, że dwie usterki naraz oznaczają pełny serwis. Do tego dochodzi to, czego tabela nie mierzy:

- **wyjaśnienie:** reguły mówią „napięcie 24,0 V < 24,3 V, więc `voltage_low`, więc wymiana baterii”. kNN może tylko pokazać sąsiadów;
- **utrzymanie:** gdy zmieni się flota, reguły musi poprawić człowiek, a model wystarczy nauczyć na nowym dzienniku, o ile ktoś go zbierze i sprawdzi;
- **odpowiedzialność:** za reguły odpowiada ich autor, który może je obronić. Za model odpowiada ten, kto go wdrożył, i to on musi sprawdzić, na jakich danych model się uczył.

W praktyce te podejścia często się łączy: model podpowiada, a reguły pilnują przypadków, w których błąd jest najdroższy.

### Inny magazyn

Każda ocena na zbiorze testowym zakłada, że nowe roboty są takie jak te z dziennika. W innym magazynie, z cięższymi ładunkami albo w cieplejszej hali, silniki mogą być o kilka stopni cieplejsze. Ten sam „gorący” robot znaczy tam co innego, a kNN o tym nie wie. Reguły technika mają ten sam problem, z tą różnicą, że próg widać w pliku. Przed użyciem modelu w nowym miejscu trzeba sprawdzić go na danych z tego miejsca.

## Ograniczenia

- **Ocena to też szacunek.** 92,1% na 1000 robotach to wynik jednej próby. Na innych 1000 robotach wyszłoby trochę inaczej.
- **Walidacja kosztuje.** Walidacja krzyżowa *K*-krotna uczy i sprawdza model *K* razy dla każdego kandydata. Przy kNN to *K* razy więcej odległości.
- **Trafność to nie wszystko.** Pomyłki mają różne koszty: przeoczona usterka kosztuje zmianę pracy robota, a zbędna naprawa kilka minut. Lekcja 6.3 pokazuje, jak to policzyć.
- **Dane z modelu.** Nasze roboty wylosowano z modelu usterek, a błędne etykiety i zbędne cechy dodaliśmy celowo. W prawdziwym dzienniku nie wiadomo, ile jest błędów.

## Prześledź ręcznie

### Przykład rozwiązany: dziesięć robotów

Dziesięć robotów z prawdziwą i przewidzianą etykietą:

<!-- generated:confusion-table example=evaluation_worked lang=pl -->
| Robot | Prawdziwa etykieta | Przewidziana etykieta |
|---|---|---|
| 1 | `wait` | `wait` |
| 2 | `replace_battery` | `replace_battery` |
| 3 | `wait` | `wait` |
| 4 | `reduce_load` | `wait` |
| 5 | `wait` | `reduce_load` |
| 6 | `wait` | `wait` |
| 7 | `reduce_load` | `reduce_load` |
| 8 | `wait` | `wait` |
| 9 | `repair_charger` | `wait` |
| 10 | `wait` | `wait` |

Macierz pomyłek: wiersz to prawdziwa etykieta, kolumna to przewidziana.

| | `wait` | `replace_battery` | `repair_charger` | `reduce_load` |
|---|---|---|---|---|
| `wait` | 5 | 0 | 0 | 1 |
| `replace_battery` | 0 | 1 | 0 | 0 |
| `repair_charger` | 1 | 0 | 0 | 0 |
| `reduce_load` | 1 | 0 | 0 | 1 |

- Trafność: 7 z 10 robotów, 7 / 10 = 0,7.
- Trafność na zepsutych robotach: 2 z 4, 2 / 4 = 0,5.
- Zepsute roboty uznane za sprawne (przewidziane `wait`): 2.
- Odpowiedź „zawsze `wait`”: 6 z 10, 6 / 10 = 0,6.
<!-- /generated -->

Model wygląda przyzwoicie (70%), ale „zawsze `wait`” ma 60%, a z czterech zepsutych robotów model rozpoznał dwa. Przeoczył przeciążenie (robot 4) i zepsutą ładowarkę (robot 9), a jednego sprawnego robota wysłał do zmniejszenia ładunku (robot 5).

### Przykład rozwiązany: wybór *k*

Trafność na części walidacyjnej każdego z trzech podziałów dla czterech wartości *k*:

<!-- generated:cv-table example=cv_worked lang=pl -->
Trafność na części walidacyjnej każdego podziału (przykładowe liczby do ćwiczenia):

| *k* | Podział 1 | Podział 2 | Podział 3 | Średnia |
|---|---|---|---|---|
| 1 | 0,88 | 0,86 | 0,87 | 0,87 |
| 5 | 0,9 | 0,91 | 0,89 | 0,9 |
| 15 | 0,92 | 0,9 | 0,91 | 0,91 |
| 51 | 0,89 | 0,9 | 0,88 | 0,89 |

Najwyższa średnia: *k* = 15, (0,92 + 0,9 + 0,91) / 3 = 0,91.
<!-- /generated -->

Wybieramy *k* = 15. Dopiero dla niego liczymy trafność na zbiorze testowym.

### Twoja kolej

Dwanaście robotów:

<!-- generated:confusion-table example=evaluation_exercise lang=pl show=inputs -->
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
<!-- /generated -->

Oraz tabela walidacji krzyżowej:

<!-- generated:cv-table example=cv_exercise lang=pl show=inputs -->
Trafność na części walidacyjnej każdego podziału (przykładowe liczby do ćwiczenia):

| *k* | Podział 1 | Podział 2 | Podział 3 |
|---|---|---|---|
| 1 | 0,86 | 0,9 | 0,88 |
| 3 | 0,91 | 0,89 | 0,92 |
| 9 | 0,93 | 0,9 | 0,91 |
| 25 | 0,92 | 0,91 | 0,9 |
<!-- /generated -->

Wpisz w `task.py`:

- `ACCURACY`: trafność na dwunastu robotach;
- `ACCURACY_ON_BROKEN`: trafność na robotach, których prawdziwa etykieta to nie `wait`;
- `MISSED_BROKEN`: liczbę zepsutych robotów, którym model przewidział `wait`;
- `ALWAYS_WAIT`: trafność odpowiedzi „zawsze `wait`” na tych samych robotach;
- `BEST_K` i `BEST_MEAN`: *k* o największej średniej trafności walidacyjnej i tę średnią.

## Własności

| | Walidacja krzyżowa *K*-krotna |
|---|---|
| Wynik | średnia trafność na *K* częściach walidacyjnych |
| Każdy przykład | sprawdzany dokładnie raz, przez model, który go nie widział |
| Koszt | *K* razy uczenie i sprawdzanie dla każdego kandydata |
| Zbiór testowy | nie bierze udziału; otwiera się go raz, dla wybranego modelu |
| Remis | wygrywa pierwsze *k* z listy |

## Częste błędy

1. **Liczba zamiast odsetka.** `accuracy` zwraca liczbę dobrych odpowiedzi, a nie ich odsetek.
2. **Zamienione wiersze i kolumny.** `confusion_matrix` zapisuje przewidzianą etykietę w wierszu, a prawdziwą w kolumnie. Macierz wygląda wtedy podobnie, ale wiersz „zepsuta ładowarka” mówi o czymś innym.
3. **Pominięta reszta.** `k_fold_splits` daje każdej części dokładnie ⌊*n* / *K*⌋ indeksów. Gdy *n* nie dzieli się przez *K*, ostatnie roboty nigdy nie trafiają do walidacji.
4. **Nachodzące na siebie części.** Części walidacyjne mają wspólne indeksy, więc niektóre roboty są sprawdzane dwa razy, a średnia nie jest średnią po wszystkich robotach.
5. **Walidacja na tym, czego model się nauczył.** `cross_validate` daje modelowi wszystkie przykłady, także walidacyjne. 1-NN znajduje wtedy każdego robota w nim samym i ma 100%.
6. **Ostatnie z równych *k*.** `choose_k` porównuje przez `>=`, więc przy remisie wygrywa ostatnie z równych *k*, a nie pierwsze.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Odsetki i średnią zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, a liczbę robotów i *k* jako liczby całkowite. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` pięć funkcji według pseudokodu:

- `accuracy(predicted, actual)`: odsetek pozycji, na których przewidywanie równa się prawdziwej etykiecie. Przy listach różnej długości albo pustych funkcja zgłasza `ValueError`;
- `confusion_matrix(predicted, actual, labels)`: słownik `macierz[prawdziwa][przewidziana]` z wierszami i kolumnami w kolejności `labels` i zerami tam, gdzie nie trafił żaden robot. Etykieta spoza `labels` daje `ValueError`;
- `k_fold_splits(n, folds)`: lista `folds` par (indeksy uczące, indeksy walidacyjne). Części walidacyjne nie nachodzą na siebie, obejmują wszystkie indeksy i różnią się wielkością najwyżej o 1, a obie listy są rosnące. Przy `folds` < 2 albo `folds` > *n* funkcja zgłasza `ValueError`;
- `cross_validate(examples, splits, k, knn)`: średnia po podziałach trafności na przykładach walidacyjnych, gdy `knn` zna tylko przykłady uczące danego podziału;
- `choose_k(examples, splits, ks, knn)`: *k* z `ks` o największym `cross_validate`, przy remisie pierwsze.

`knn` to funkcja `knn(examples, features, k)`, która zwraca etykietę, np. `knn_classify` z lekcji 7.1. Testy i notebook podają ją jako argument, więc `task.py` nic nie importuje. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `accuracy` na przykładach i błąd przy złych listach;
- `confusion_matrix` w dwóch kolejnościach etykiet, z etykietą, której nikt nie dostał, sumę przekątnej i błąd przy nieznanej etykiecie;
- `k_fold_splits` dla *n* = 10, 11, 12 i 23 oraz 2–5 części: pokrycie, rozłączność, wielkości i kolejność, a także błąd przy złej liczbie części;
- `cross_validate` na 60 standaryzowanych robotach z dziennika, przy częściach równej wielkości, porównane z wersją wzorcową;
- że `cross_validate` podaje funkcji `knn` tylko przykłady uczące danego podziału, w ich kolejności, i właściwe *k*;
- `choose_k` w porównaniu z wersją wzorcową i remis;
- że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.learning.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/07_machine_learning/02_generalization
```

Zacznij od `accuracy` i `confusion_matrix`, potem napisz `k_fold_splits`, a na końcu `cross_validate` i `choose_k`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego trafność na danych uczących nie mówi, jak model poradzi sobie z nowymi robotami.
- Potrafisz wyjaśnić, dlaczego *k* wybiera się walidacją, a nie na zbiorze testowym.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Sposobu podziału.** Kolejne bloki i rozdawanie indeksów po kolei (indeks *i* do części *i* mod *K*) spełniają wszystkie warunki. Testy przyjmują oba.
- **Średniej z części a wspólnej trafności.** Przy częściach różnej wielkości średnia trafności części różni się lekko od trafności liczonej na wszystkich robotach naraz. Testy `cross_validate` używają części równej wielkości, więc oba sposoby przechodzą. Pseudokod liczy średnią z części.
- **Tasowania i standaryzacji w każdej części.** Testy nie sprawdzają, czy dane zostały przetasowane ani czy statystyki liczono osobno w każdym podziale.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym przeuczenie różni się od pecha w jednym podziale.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.learning.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Trafność na dzienniku uczącym i na robotach testowych w zależności od *k*.
2. Błędne etykiety i cechy bez znaczenia.
3. Krzywa uczenia: od 50 do 2000 robotów uczących.
4. Wybór *k* walidacją krzyżową Twoimi funkcjami, a potem jedna ocena na zbiorze testowym.
5. Reguły technika a kNN: trafność, macierze pomyłek i wyjaśnienie dla jednego robota.
6. Twoja kolej: zmień jeden próg technika.

## Pytania kontrolne

1. kNN z *k* = 1 ma na dzienniku uczącym trafność 100%, a na robotach testowych 89,7%. Skąd te 100%? Co by się stało, gdyby ktoś chwalił model tą liczbą?
2. Ktoś sprawdził osiem wartości *k* na zbiorze testowym i podaje najlepszą trafność, 92,1%, jako ocenę modelu. Co jest nie tak? Jak uczciwie wybrać *k* i ocenić model?
3. Po zmianie 12% etykiet na losowe trafność 1-NN spada z 89,7% do 79,7%, a kNN z *k* = 15 tylko do 91,7%. Dlaczego większe *k* lepiej znosi błędne etykiety? Czy zawsze opłaca się brać duże *k*?
4. Reguły technika mają trafność 88,7% i rozpoznają 5 z 6 robotów z `full_service`. kNN z *k* = 15 ma 92,1% i nie rozpoznaje żadnego z nich. Którego rozwiązania użyłbyś w serwisie i dlaczego? Co oprócz trafności bierzesz pod uwagę?
5. Model nauczony na dzienniku z jednego magazynu trafia do magazynu, w którym silniki są średnio o 5 °C cieplejsze. Co może się stać z odpowiedziami kNN, a co z regułami technika? Jak to wykryć przed wdrożeniem?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: accuracy i confusion_matrix</summary>

`accuracy`: najpierw sprawdź długości. Policz pozycje, na których `p == a` w `zip(predicted, actual)`, i podziel przez `len(actual)`. `confusion_matrix`: zbuduj `{prawdziwa: {przewidziana: 0 for przewidziana in labels} for prawdziwa in labels}`, a potem dla każdej pary dodaj 1 do `macierz[prawdziwa][przewidziana]`. Etykietę spoza słownika wykryjesz przez `not in`.

</details>

<details>
<summary>Podpowiedź 2: k_fold_splits</summary>

Dla `j` od 0 do `folds − 1`: `start = j * n // folds`, `end = (j + 1) * n // folds`. Walidacja to `list(range(start, end))`, a uczenie to `list(range(start)) + list(range(end, n))`. Ostatnia część kończy się na `n`, więc nic nie ginie.

</details>

<details>
<summary>Podpowiedź 3: cross_validate i choose_k</summary>

W `cross_validate` dla każdego podziału zbuduj `part = [examples[i] for i in training]`, zgadnij etykietę każdego robota walidacyjnego przez `knn(part, examples[i][0], k)`, policz trafność swoją funkcją `accuracy` i dopisz ją do listy. Zwróć średnią z listy. W `choose_k` licz `cross_validate` dla każdego `k` po kolei i zmieniaj wybór tylko przy wyniku ściśle większym.

</details>

## Co zapamiętać

- Model ocenia się na danych, których nie widział. Trafność na danych uczących mówi tylko o dopasowaniu.
- Małe *k* przeucza kNN, a bardzo duże go niedoucza. Najlepsze *k* zależy od szumu w etykietach, od cech i od ilości danych.
- Parametry wybiera się walidacją (najlepiej krzyżową), a zbiór testowy otwiera się raz, na końcu.
- Reguły pisane ręcznie i modele z danych mają różne mocne strony: model zwykle jest trafniejszy, reguły umieją się wytłumaczyć i radzą sobie z przypadkami, których w danych prawie nie ma.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/07_machine_learning/02_generalization/](../../../solutions/07_machine_learning/02_generalization/).
- Następna lekcja: [7.3 Perceptron i mała sieć neuronowa](../03_perceptron/README.pl.md). Model, który zamiast pamiętać cały dziennik, uczy się kilku wag.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 19.4 (wybór modelu, walidacja krzyżowa, przeuczenie).
- T. Hastie, R. Tibshirani, J. Friedman, *The Elements of Statistical Learning*, 2nd ed., Springer, 2009, rozdz. 7 (ocena i wybór modelu).
- R. Kohavi, „A study of cross-validation and bootstrap for accuracy estimation and model selection”, *Proceedings of IJCAI-95*, 1995, s. 1137–1145.
