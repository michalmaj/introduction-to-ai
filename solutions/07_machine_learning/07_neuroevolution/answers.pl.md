[English](answers.md) | **Polski**

# Lekcja 7.7 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/07_machine_learning/07_neuroevolution/README.pl.md).

## Część A

```python
OUTPUTS = (0, 0, 1, 1)
WRONG = 2
GENES_4_3_5 = 35
MINUTES_LOST = 118.0
```

<!-- generated:genome-table example=genome_exercise lang=pl -->
Sieć (2, 2, 1) ma 9 genów:

| Gen | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Wartość | 2 | 1 | −1 | 1 | 1 | −2 | 1 | −1 | 0 |

Po odkodowaniu każdy neuron bierze swoje wagi, a potem wyraz wolny:

| Neuron | Geny | Wagi | Wyraz wolny |
|---|---|---|---|
| ukryty 1 | 1–3 | (2; 1) | −1 |
| ukryty 2 | 4–6 | (1; 1) | −2 |
| wyjściowy | 7–9 | (1; −1) | 0 |

Sieć na wejściach XOR, z funkcją skoku (1, gdy *z* > 0, inaczej 0):

| *x*₁ | *x*₂ | *z* ukrytego 1 | *h*₁ | *z* ukrytego 2 | *h*₂ | *z* wyjściowego | Wyjście | XOR | Dobrze? |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | −1 | 0 | −2 | 0 | 0 | 0 | 0 | tak |
| 0 | 1 | 0 | 0 | −1 | 0 | 0 | 0 | 1 | nie |
| 1 | 0 | 1 | 1 | −1 | 0 | 1 | 1 | 1 | tak |
| 1 | 1 | 2 | 1 | 0 | 0 | 1 | 1 | 0 | nie |

Błędne wyjścia: 2 z 4.
<!-- /generated -->

Neuron ukryty 1 liczy skok(2*x*<sub>1</sub> + *x*<sub>2</sub> − 1), neuron ukryty 2 skok(*x*<sub>1</sub> + *x*<sub>2</sub> − 2), a wyjście skok(*h*<sub>1</sub> − *h*<sub>2</sub>). Pułapką są sumy równe zeru. Funkcja skoku daje 1 tylko dla *z* > 0, więc dla (0, 1) neuron ukryty 1 daje 0, a dla (1, 1) neuron ukryty 2 też daje 0. Sieć myli się na (0, 1) i na (1, 1).

Sieć (4, 3, 5) ma trzy neurony ukryte po 4 wagi i wyrazie wolnym, czyli 3 · 5 = 15 genów, oraz pięć neuronów wyjściowych po 3 wagi i wyrazie wolnym, czyli 5 · 4 = 20 genów. Razem 35.

<!-- generated:minutes-table example=minutes_exercise lang=pl -->
| Robot | Naprawa | Właściwa naprawa (etykieta) | Koszt naprawy | Usterka zostaje? | Stracone minuty |
|---|---|---|---|---|---|
| 1 | `reduce_load` | `wait` | 5 | nie | 5 |
| 2 | `wait` | `replace_battery` | 0 | tak, + 200 | 200 |
| 3 | `full_service` | `reduce_load` | 150 | nie | 150 |
| 4 | `replace_battery` | `full_service` | 30 | tak, + 200 | 230 |
| 5 | `reduce_load` | `reduce_load` | 5 | nie | 5 |

Średnio (5 + 200 + 150 + 230 + 5) / 5 = 118 min na robota.
<!-- /generated -->

Niepotrzebne zmniejszenie ładunku u sprawnego robota kosztuje tylko 5 minut. Pełny serwis robota przeciążonego to 150 minut, choć wystarczyłoby 5. Najdrożej kosztują roboty, którym usterka zostaje: przeoczona bateria (200) i sama wymiana baterii u robota z dwiema usterkami (30 + 200).

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `decode` najpierw sprawdza długość genomu, potem idzie indeksem po genach. `minutes_lost` korzysta z pomocniczej funkcji `fixed`, która mówi, czy naprawa usuwa usterki robota. `mutate` buduje nową listę. `evolve` trzyma listę strat równoległą do populacji, elitę kopiuje przez `list(...)`, a turniej wybiera najmniejszą stratę pomocniczą funkcją `smallest`, przy remisie pierwszego zawodnika.

Alternatywy:

- [decode_with_an_iterator.py](alternatives/decode_with_an_iterator.py) czyta geny iteratorem (`next`), więc nie liczy pozycji;
- [evolve_with_min_key.py](alternatives/evolve_with_min_key.py) szuka elity i zwycięzców turniejów przez `min` z kluczem, które przy remisie zwraca pierwszy element, zgodnie z regułą.

## Pytania kontrolne

### 1. Dlaczego stracone minuty nie mają gradientu

Wyniki klasyfikatora zależą od wag liniowo, ale naprawę wybiera największy wynik. Mała zmiana jednej wagi trochę zmienia wyniki, a kolejność największego zwykle zostaje ta sama. Żaden robot nie dostaje wtedy innej naprawy i stracone minuty się nie zmieniają: pochodna wynosi zero. Gdy zmiana jest akurat taka, że u jakiegoś robota wygrywa inna naprawa, strata skacze o kilkadziesiąt albo kilkaset minut podzielone przez liczbę robotów. Funkcja jest schodkowa: płaska prawie wszędzie, z uskokami. Gradient nic nie mówi o tym, w którą stronę iść. Regresja softmax omija ten problem, bo uczy się na gładkiej entropii krzyżowej, ale to inny cel: trafianie w etykiety, nie oszczędzanie minut.

Dobra odpowiedź zawiera:

- że wybór największego wyniku sprawia, że małe zmiany wag zwykle nie zmieniają decyzji (pochodna zero), a czasem zmieniają je skokowo;
- że gładka strata softmax to inny cel niż stracone minuty.

### 2. Ewolucja, która utknęła

Sieć z ziarnem 4 daje na wejściach (0, 0), (0, 1), (1, 0), (1, 1) wyjścia 0; 0,5; 1; 0,5. Dla (0, 1) i (1, 1) oba neurony ukryte dają 0, więc neuron wyjściowy dostaje dla obu wejść to samo i musi dać to samo wyjście. Cele są różne (1 i 0), więc najlepsze, co może zrobić, to 0,5, a każde z tych wejść kosztuje 0,25. Mała zmiana wag nie wyprowadza neuronów ukrytych z zera, więc strata się nie poprawia: to plateau, minimum lokalne w sensie lekcji 4.1. Pomaga to samo co tam: kilka niezależnych przebiegów i wybór najlepszego, większa mutacja (`scale` albo `rate`), większa populacja albo więcej pokoleń (ziarno 1 wyszło z takiego plateau po ok. 30 pokoleniach). Można też dać sieci trzeci neuron ukryty, wtedy dróg do rozwiązania jest więcej, jak w lekcji 7.3.

Dobra odpowiedź zawiera:

- interpretację straty 0,5: sieć nie odróżnia dwóch wejść o różnych celach, więc daje dla nich 0,5;
- środki z przeszukiwania lokalnego: restarty, większa różnorodność, większa populacja albo sieć.

### 3. Oceny a epoki przy tysiącu wag

Przy 9 wagach ewolucja potrzebuje ok. 13 ocen na epokę spadku gradientu. Gradient z jednego przejścia wstecz daje kierunek dla wszystkich wag naraz, a jego koszt rośnie mniej więcej tak jak koszt przejścia w przód. Ewolucja musi ten kierunek znaleźć losowymi zmianami, a w tysiącu wymiarów losowa zmiana rzadko jest dobra, więc potrzeba dużo więcej ocen. Różnica rośnie z liczbą wag. Ewolucję wybrałbym mimo to, gdy celu nie da się różniczkować (stracone minuty, wynik gry, ocena z symulacji), gdy szukam też kształtu sieci, a nie tylko wag, albo gdy mam wiele maszyn i oceny da się liczyć równolegle (Salimans i in., 2017).

Dobra odpowiedź zawiera:

- że gradient daje kierunek dla wszystkich wag naraz, a ewolucja potrzebuje coraz więcej ocen przy coraz większej liczbie wag;
- sytuacje, w których ewolucja ma sens: cel bez gradientu, symulacja, równoległość.

### 4. Który klasyfikator wdrożyć

Liczą się minuty: klasyfikator z ewolucji oszczędza ok. 4,9 minuty na robota, czyli przy 1000 robotów ok. 80 godzin pracy. Za to wysyła 179 sprawnych robotów na zmniejszenie ładunku. W modelu to tylko 5 minut każde, ale technik słusznie zapyta, czy to naprawdę wszystko: robot z mniejszym ładunkiem robi więcej kursów, a magazynierzy przestaną ufać podpowiedziom, które często są „na wszelki wypadek”. Rozsądnie jest najpierw sprawdzić, czy koszty w modelu obejmują wszystko, i ewentualnie dopisać koszt niepotrzebnego zmniejszenia ładunku. Potem warto pokazać technikowi, dlaczego klasyfikator tak robi: przeoczone przeciążenie kosztuje 200 minut. Klasyfikator, którego decyzji nikt nie rozumie, trudno utrzymać, nawet jeśli w liczbach wygrywa.

Dobra odpowiedź zawiera:

- porównanie w minutach (o tym decyduje cel) z zauważeniem kosztów, których model nie zna;
- że wdrożenie wymaga zrozumienia i zaufania technika, a cel może wymagać poprawy.

### 5. Inne koszty

Przy przestoju 50 minut przeoczona usterka kosztuje niewiele więcej niż niektóre naprawy. Ubezpieczanie się niepotrzebnymi naprawami przestaje się opłacać, więc ewolucja wysyła mniej sprawnych robotów do naprawy, a trafność rośnie do 89,1%. Klasyfikator z ewolucji nadal traci mniej minut niż regresja softmax (4,1 wobec 5,7), bo uczy się na tych kosztach, które naprawdę obowiązują. Koszty powinien ustalać serwis, czyli ludzie, którzy znają cenę przestoju i odpowiadają za decyzje, a nie programista ani algorytm. Gdy koszty się zmienią, klasyfikator trzeba wyewoluować od nowa i sprawdzić. Pytanie, kto ustala cele systemów uczących się i kto odpowiada za ich skutki, wraca w module 9.

Dobra odpowiedź zawiera:

- wyjaśnienie zmiany: tańszy przestój zmniejsza opłacalność niepotrzebnych napraw;
- że cel ustalają ludzie odpowiedzialni za serwis i że trzeba go aktualizować.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, XOR, 20 przebiegów (50 osobników, 200 pokoleń, `rate` 0,2, `scale` 0,5) | rozwiązany w 13 z 20; oceny do rozwiązania: mediana 3186, od 2527 do 5304 |
| Eksperyment 1, ziarna 1–4 | 1: rozwiązany po 5304 ocenach (plateau 0,5 od 46. do 75. pokolenia); 2: po 3479; 3: po 3291; 4: utknął na stracie 0,5, wyjścia 0; 0,5; 1; 0,5 |
| Eksperyment 2, spadek gradientu (krok 2, do 5000 epok) | rozwiązany w 17 z 20, mediana 238 epok; ok. 13,4 oceny na epokę |
| Eksperyment 3, dziennik uczący, 18 050 ocen | ziarno 0: 8,33 min na robota, ziarno 1: 8,41 |
| Eksperyment 3, roboty testowe: trafność / zepsute rozpoznane / minuty | zawsze `wait` 83,8% / 0% / 32,4; regresja softmax 92,5% / 63,0% / 14,4; ewolucja 77,6% / 81,5% / 9,5 |
| Eksperyment 4, ewolucja | 179 sprawnych robotów na `reduce_load`; 99 ze 102 przeciążeń rozpoznanych (softmax: 68); pełny serwis nigdy |
| Eksperyment 5, przestój 50 min | ewolucja: trafność 89,1%, 4,1 min na robota; regresja softmax: 92,5%, 5,7 min |
| Czas obliczeń | 25 genów, 18 050 ocen: ok. 0,8 s; 20 przebiegów XOR: ok. 2,5 s |
| Czas notebooka | ok. 16 s na wersję językową |
