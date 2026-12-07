[English](answers.md) | **Polski**

# Lekcja 6.6 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/06_naive_bayes/README.pl.md).

## Część A

```python
PRIOR_WAIT = 0.400
P_LIGHT_GIVEN_BATTERY = 0.800
P_HOT_GIVEN_WAIT = 0.333
FIRST = "replace_battery"
SECOND = "reduce_load"
```

<!-- generated:nb-table example=nb_exercise lang=pl -->
Roboty uczące:

| Robot | `light` | `hot` | Etykieta |
|---|---|---|---|
| 1 | T | F | `replace_battery` |
| 2 | F | T | `reduce_load` |
| 3 | F | F | `wait` |
| 4 | T | F | `replace_battery` |
| 5 | F | T | `reduce_load` |
| 6 | F | F | `wait` |
| 7 | T | T | `replace_battery` |
| 8 | F | F | `wait` |
| 9 | F | T | `reduce_load` |
| 10 | F | T | `wait` |

Nowe roboty: (`light` = T, `hot` = T) i (`light` = F, `hot` = T).

Wygładzanie Laplace’a z α = 1: P(objaw | etykieta) = (roboty z objawem + 1) / (roboty z etykietą + 2).

| Etykieta | Roboty | P(etykieta) | z `light` | P(`light` \| etykieta) | z `hot` | P(`hot` \| etykieta) |
|---|---|---|---|---|---|---|
| `replace_battery` | 3 | 0,3 | 3 | (3 + 1) / (3 + 2) = 0,8 | 1 | (1 + 1) / (3 + 2) = 0,4 |
| `reduce_load` | 3 | 0,3 | 0 | (0 + 1) / (3 + 2) = 0,2 | 3 | (3 + 1) / (3 + 2) = 0,8 |
| `wait` | 4 | 0,4 | 0 | (0 + 1) / (4 + 2) ≈ 0,1667 | 1 | (1 + 1) / (4 + 2) ≈ 0,3333 |

**Nowy robot 1:** `light` = T, `hot` = T.

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \| objawy) |
|---|---|---|---|
| `replace_battery` | 0,3 · 0,8 · 0,4 | 0,096 | ≈ 0,578 |
| `reduce_load` | 0,3 · 0,2 · 0,8 | 0,048 | ≈ 0,289 |
| `wait` | 0,4 · 0,1667 · 0,3333 | ≈ 0,0222 | ≈ 0,134 |
| Suma | | ≈ 0,1662 | 1 |

Najbardziej prawdopodobna etykieta: `replace_battery`, P ≈ 0,578.

**Nowy robot 2:** `light` = F, `hot` = T. Brak objawu wnosi 1 − P(objaw | etykieta).

| Etykieta | P(etykieta) · czynniki objawów | Iloczyn | P(etykieta \| objawy) |
|---|---|---|---|
| `replace_battery` | 0,3 · (1 − 0,8) · 0,4 | 0,024 | ≈ 0,073 |
| `reduce_load` | 0,3 · (1 − 0,2) · 0,8 | 0,192 | ≈ 0,587 |
| `wait` | 0,4 · (1 − 0,1667) · 0,3333 | ≈ 0,1111 | ≈ 0,34 |
| Suma | | ≈ 0,3271 | 1 |

Najbardziej prawdopodobna etykieta: `reduce_load`, P ≈ 0,587.
<!-- /generated -->

Etykietę `wait` ma 4 z 10 robotów, więc P(`wait`) = 0,4. Wszystkie 3 roboty z `replace_battery` mają lampkę: (3 + 1) / (3 + 2) = 0,8. Jeden z 4 robotów z `wait` ma gorący silnik: (1 + 1) / (4 + 2) ≈ 0,333. Pierwszy nowy robot ma oba objawy. Iloczyny to 0,3 · 0,8 · 0,4 = 0,096 dla `replace_battery`, 0,3 · 0,2 · 0,8 = 0,048 dla `reduce_load` i 0,4 · 0,1667 · 0,3333 ≈ 0,022 dla `wait`, więc wygrywa wymiana baterii. Drugi robot ma gorący silnik bez lampki. Iloczyny to 0,3 · 0,2 · 0,4 = 0,024, 0,3 · 0,8 · 0,8 = 0,192 i 0,4 · 0,8333 · 0,3333 ≈ 0,111, więc wygrywa `reduce_load`, choć `wait` jest częstszą etykietą.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `train` liczy w jednym przejściu po danych, a kolejność etykiet zachowuje zwykły słownik. `class_posterior` daje etykiecie z czynnikiem 0 wynik −∞, normalizuje po odjęciu największego wyniku i zgłasza `ValueError`, gdy wszystkie wyniki są równe −∞. `classify` zmienia wybór tylko przy ściśle większym prawdopodobieństwie.

Alternatywy:

- [train_with_counters.py](alternatives/train_with_counters.py) liczy etykiety i pary (etykieta, objaw) przez `collections.Counter`;
- [posterior_with_log_sum_exp.py](alternatives/posterior_with_log_sum_exp.py) liczy logarytm sumy wszystkich czynników (log-sum-exp) i odejmuje go od każdego wyniku. To ta sama normalizacja zapisana na logarytmach.

## Pytania kontrolne

### 1. Klasyfikator A czy B

To zależy od kosztów pomyłek, a nie od samej trafności. Trafność liczy każdą pomyłkę tak samo, a dla serwisu nierozpoznany zepsuty robot kosztuje całą zmianę (200 minut), zaś niepotrzebna naprawa tylko koszt naprawy, np. 5 minut zmniejszenia ładunku. Klasyfikator B myli się częściej, ale głównie na sprawnych robotach. Jeśli te pomyłki są tanie, B może tracić mniej minut niż A. Uczciwe porównanie to średnia strata na robota, jak w eksperymencie 4. Tam reguła, która częściej „naprawia na zapas”, traci 9,2 minuty zamiast 18,4.

Dobra odpowiedź zawiera:

- że trafność traktuje wszystkie pomyłki jednakowo;
- że pomyłki mają różne koszty i porównanie powinno je uwzględniać (stracone minuty, oczekiwana użyteczność).

### 2. α = 0 przy małej liczbie robotów

Przy 10 albo 30 robotach wiele par (etykieta, objaw) nie pojawia się ani razu. Bez wygładzania P(objaw | etykieta) jest wtedy równe 0 albo 1, a nowy robot z takim objawem (albo bez niego) wyklucza etykietę. Gdy każda etykieta ma choć jeden taki czynnik, klasyfikator nie ma odpowiedzi. W eksperymencie 2 dotyczy to 19,7% robotów testowych przy 10 robotach uczących i 7,9% przy 30. Przy 100 i więcej robotach prawie każda etykieta ma już przykłady z każdym objawem i bez niego, więc braki odpowiedzi praktycznie znikają (0,0% po zaokrągleniu), a wyniki z α = 0 i α = 1 prawie się zrównują.

Dobra odpowiedź zawiera:

- że zera biorą się z par, które nie wystąpiły w małej próbie;
- że jeden zerowy czynnik wyklucza etykietę, a gdy wykluczone są wszystkie, nie ma odpowiedzi;
- że problem znika, gdy danych jest dużo, a wygładzanie usuwa go od razu.

### 3. Lampka i wolna jazda

Naiwny klasyfikator traktuje lampkę i wolną jazdę jak dwa niezależne dowody i mnoży ich czynniki. W sieci oba objawy często mają tę samą przyczynę, usterkę zasilania. Gdy jedna usterka zasilania tłumaczy oba objawy, drugi objaw dodaje mniej, niż liczy klasyfikator. Klasyfikator liczy więc ten sam dowód dwa razy i jest zbyt pewny siebie. W eksperymencie 3 przy lampce i wolnej jeździe (TFTF) klasyfikator z dokładnymi liczbami z sieci daje `replace_battery` prawdopodobieństwo 0,785, a sieć 0,664. Etykietę założenie zmienia rzadko, tylko gdy etykiety są bliskie. Nawet klasyfikator z dokładnymi liczbami wybiera inaczej niż sieć tylko przy dwóch kombinacjach objawów: przy lampce, wolnym ładowaniu i wolnej jeździe (TTTF) wymianę baterii zamiast naprawy ładowarki, a przy wolnym ładowaniu i wolnej jeździe (FTTF) naprawę ładowarki zamiast czekania. Pozostałe różnice klasyfikatora nauczonego z 2000 robotów (TTFF i TFTT) znikają przy dokładnych liczbach, więc biorą się z małej liczby robotów z rzadkimi etykietami, a nie z założenia. Klasyfikator z dokładnymi liczbami daje tę samą etykietę co sieć dla 98,7% robotów testowych.

Dobra odpowiedź zawiera:

- że klasyfikator mnoży oba czynniki, jakby objawy były niezależne, i liczy wspólną przyczynę dwa razy;
- że daje to zbyt pewne prawdopodobieństwa;
- że etykieta zmienia się tylko przy bliskich etykietach, a część różnic z eksperymentu 3 wynika z małej próby, nie z założenia.

### 4. Odjęcie największego wyniku

exp(*a* − *m*) = exp(*a*) / exp(*m*), więc odjęcie tej samej liczby *m* od każdego wyniku mnoży wszystkie wagi przez ten sam czynnik. Normalizacja ten czynnik skraca, więc rozkład się nie zmienia. Przy 600 objawach równych 0,2 wyniki wynoszą około 600 · log 0,2 ≈ −966. exp(−966) to w liczbach `float` zero, więc bez odjęcia wszystkie wagi byłyby zerami, a normalizacja dzieliłaby 0 przez 0. Po odjęciu największy wynik daje exp(0) = 1, a pozostałe ułamki, które da się zapisać.

Dobra odpowiedź zawiera:

- że wspólny czynnik skraca się przy normalizacji;
- że bez odjęcia exp bardzo ujemnych wyników daje zera i dzielenie 0 przez 0.

### 5. Inny magazyn

Klasyfikator zakłada, że nowe roboty mają ten sam rozkład etykiet i objawów co roboty z rejestru. W magazynie z cięższymi ładunkami przeciążenia są częstsze, więc prior `reduce_load` jest zaniżony. Gorący silnik może też zdarzać się u sprawnych robotów, więc znaczy co innego. Klasyfikator będzie wtedy pewny siebie i będzie się mylił. Przed użyciem trzeba go sprawdzić na próbce robotów z nowego magazynu, dla których znana jest właściwa naprawa, i w razie potrzeby nauczyć od nowa. Odpowiada za to zespół, który wdraża system, razem z serwisem nowego magazynu. Ludzie powinni móc zakwestionować podpowiedź, zwłaszcza na początku.

Dobra odpowiedź zawiera:

- zmianę rozkładu: inne częstości etykiet albo inne znaczenie objawów;
- sprawdzenie na danych z nowego miejsca przed wdrożeniem;
- kto za to odpowiada i że ludzie mogą podważyć podpowiedź.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, trafność na 1000 robotach testowych | naiwny Bayes 90,6%; zawsze `wait` 84,5% |
| Eksperyment 1, trafność na 155 zepsutych robotach | 46,5% |
| Eksperyment 1, najczęstsze pomyłki | `reduce_load` wzięte za `wait` 46 razy, `replace_battery` za `wait` 15 razy, `wait` za `replace_battery` 9 razy; `repair_charger` nie wybrany ani razu |
| Eksperyment 2, α = 1: 10 / 30 / 100 / 300 / 1000 / 2000 robotów | 86,6% / 88,6% / 89,9% / 90,2% / 90,4% / 90,6% |
| Eksperyment 2, α = 0 | 75,5% / 82,4% / 89,3% / 90,1% / 90,3% / 90,6% |
| Eksperyment 2, brak odpowiedzi przy α = 0 | 19,7% / 7,9% / 0,0% od 100 robotów (po zaokrągleniu) |
| Eksperyment 3, trafność | naiwny Bayes 90,6%; z dokładnymi liczbami z sieci 90,5%; prawdziwa sieć 90,0% |
| Eksperyment 3, ta sama etykieta co sieć | naiwny Bayes u 97,6% robotów; z dokładnymi liczbami u 98,7% |
| Eksperyment 3, różnice z małej próby | lampka i wolne ładowanie (TTFF): Bayes `replace_battery`, z dokładnymi liczbami i sieć `repair_charger`; lampka, wolna jazda i gorący silnik (TFTT): Bayes `full_service`, z dokładnymi liczbami i sieć `reduce_load` |
| Eksperyment 3, różnice z założenia o niezależności | TTTF: Bayes i z dokładnymi liczbami `replace_battery`, sieć `repair_charger`; FTTF: z dokładnymi liczbami `repair_charger`, Bayes i sieć `wait` |
| Eksperyment 4, stracone minuty na robota | zawsze `wait` 31,0; najbardziej prawdopodobna etykieta 18,4; największa EU przy rozkładzie z klasyfikatora 9,2; to samo przy rozkładzie z sieci 9,2 |
| Eksperyment 4, naprawy przy największej EU | `wait` 745, `reduce_load` 172, `replace_battery` 83 |
| Eksperyment 5, bez `motor_hot`, α = 1 | trafność 90,0%; na zepsutych robotach 66,5% |
| Czas wykonania notebooka | ok. 12 s na wersję językową |

Na tych 1000 robotach testowych naiwny Bayes trafia nawet nieco częściej niż prawdziwa sieć (90,6% wobec 90,0%). To przypadek tej próby: najbardziej prawdopodobna etykieta z prawdziwego rozkładu jest najlepsza średnio, a różnica wynika z 24 robotów o rzadkich kombinacjach objawów, przy których obie metody wybierają różnie. W eksperymencie 5 brak temperatury silnika zmienia rodzaj pomyłek. Bez niej każdy robot, który jeździ wolno bez lampki, dostaje `reduce_load`. Klasyfikator rozpoznaje więc więcej przeciążonych robotów, ale „naprawia” też część sprawnych, a trafność ogólna lekko spada. Sama trafność nie mówi, który z tych klasyfikatorów jest lepszy dla serwisu: trzeba policzyć koszty, jak w eksperymencie 4.
