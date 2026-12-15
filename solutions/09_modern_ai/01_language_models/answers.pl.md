[English](answers.md) | **Polski**

# Lekcja 9.1 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/09_modern_ai/01_language_models/README.pl.md).

## Część A

```python
P_DOCK_AFTER_PICK = 0.6
P_PICK_AFTER_CHARGE_SMOOTHED = 0.25

P_PICK_COLD = 0.9
P_PICK_HOT = 0.634

PERPLEXITY = 1.821
PERPLEXITY_SMOOTHED = 3.078
```

### 1. Bigramy

<!-- generated:ngram-table example=bigram_exercise lang=pl -->
Dzienniki zdarzeń robota, każdy to jedno zdanie: `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`. Słownik *V*: `charge`, `dock`, `pick`, `start`, `</s>` (|*V*| = 5).

P(*w* | kontekst) = (liczba + *k*) / (suma + *k* · |*V*|). Bez wygładzania *k* = 0, z wygładzaniem add-1 *k* = 1.

| Kontekst | Następne zdarzenia (liczby) | Suma | P bez wygładzania | P z add-1 |
|---|---|---|---|---|
| `<s>` | `start` 4 | 4 | `start` 1 | `start` ≈ 0,5556; każde inne ≈ 0,1111 |
| `charge` | `charge` 1, `dock` 1, `pick` 1 | 3 | `charge` ≈ 0,3333; `dock` ≈ 0,3333; `pick` ≈ 0,3333 | `charge` 0,25; `dock` 0,25; `pick` 0,25; każde inne 0,125 |
| `dock` | `</s>` 4 | 4 | `</s>` 1 | `</s>` ≈ 0,5556; każde inne ≈ 0,1111 |
| `pick` | `dock` 3, `charge` 1, `pick` 1 | 5 | `dock` 0,6; `charge` 0,2; `pick` 0,2 | `dock` 0,4; `charge` 0,2; `pick` 0,2; każde inne 0,1 |
| `start` | `pick` 3, `charge` 1 | 4 | `pick` 0,75; `charge` 0,25 | `pick` ≈ 0,4444; `charge` ≈ 0,2222; każde inne ≈ 0,1111 |
<!-- /generated -->

Po `pick` w dziennikach było pięć zdarzeń: trzy razy `dock`, raz `pick` i raz `charge`, więc P(`dock` | `pick`) = 3/5. Po `charge` były trzy zdarzenia, w tym jedno `pick`. Z add-1 licznik rośnie do 2, a suma o |*V*| = 5, czyli do 8: (1 + 1) / (3 + 5) = 0,25. Słownik ma pięć słów, bo END też jest słowem.

### 2. Temperatura

<!-- generated:temperature-table example=temperature_exercise lang=pl -->
Rozkład następnego zdarzenia po `start`: `pick` 0,75; `charge` 0,25. Temperatury *T*: 0,5 i 2.

Każde *p* podnosimy do potęgi 1/*T*, a potem dzielimy przez sumę, żeby wyniki znów sumowały się do 1.

| *T* | *p*<sup>1/*T*</sup> | Suma | Po normalizacji |
|---|---|---|---|
| 0,5 | `pick` 0,5625; `charge` 0,0625 | 0,625 | `pick` 0,9; `charge` 0,1 |
| 2 | `pick` ≈ 0,866; `charge` 0,5 | ≈ 1,366 | `pick` ≈ 0,634; `charge` ≈ 0,366 |
<!-- /generated -->

Przy *T* = 0,5 prawdopodobieństwa podnosimy do kwadratu: 0,5625 i 0,0625, a po normalizacji `pick` ma 0,9. Przy *T* = 2 bierzemy pierwiastki: 0,866 i 0,5, a `pick` ma 0,866 / 1,366 ≈ 0,634. Niska temperatura wzmacnia przewagę częstszego zdarzenia, a wysoka ją zmniejsza, ale nie odwraca.

### 3. Perpleksja

<!-- generated:perplexity-trace example=perplexity_exercise lang=pl -->
Model: bigramy z dzienników `start pick charge pick dock`, `start pick pick dock`, `start charge charge dock`, `start pick dock`; słownik ma 5 słów razem z `</s>`. Dzienniki testowe: `start charge pick dock` bez wygładzania, `start dock` z add-1.

Perpleksja to exp(−średnia ln P) po wszystkich przewidywanych tokenach, razem z `</s>`, bez `<s>`.

**`start charge pick dock`, bez wygładzania**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | 1 | 0 |
| 2 | `start` | `charge` | 0,25 | ≈ −1,3863 |
| 3 | `charge` | `pick` | ≈ 0,3333 | ≈ −1,0986 |
| 4 | `pick` | `dock` | 0,6 | ≈ −0,5108 |
| 5 | `dock` | `</s>` | 1 | 0 |

Suma ln P ≈ −2,9957, średnia ≈ −0,5991, perpleksja = exp(−średnia) ≈ 1,821.

**`start dock`, add-1**

| Krok | Kontekst | Token | P | ln P |
|---|---|---|---|---|
| 1 | `<s>` | `start` | ≈ 0,5556 | ≈ −0,5878 |
| 2 | `start` | `dock` | ≈ 0,1111 | ≈ −2,1972 |
| 3 | `dock` | `</s>` | ≈ 0,5556 | ≈ −0,5878 |

Suma ln P ≈ −3,3728, średnia ≈ −1,1243, perpleksja = exp(−średnia) ≈ 3,078.
<!-- /generated -->

W pierwszym dzienniku iloczyn prawdopodobieństw to 1 · 1/4 · 1/3 · 3/5 · 1 = 0,05, a przewidywanych tokenów jest pięć, razem z END. Perpleksja to 0,05<sup>−1/5</sup> = 20<sup>1/5</sup> ≈ 1,821. W drugim dzienniku `dock` po `start` nie wystąpiło, więc bez wygładzania perpleksja byłaby nieskończona. Z add-1 iloczyn to 5/9 · 1/9 · 5/9 = 25/729, a perpleksja (729/25)<sup>1/3</sup> ≈ 3,078. Częsty błąd to pominięcie END: dzieli się wtedy przez 4 albo 2 zamiast przez 5 albo 3.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `ngram_counts` dopełnia każde zdanie tokenami START i END i liczy w słownikach słowników. `next_word_probs` zwraca słownik w kolejności słownika. `generate` trzyma osobno historię z tokenami START i zwracane słowa, a losuje jedną liczbą `rng.random()`, przechodząc po rozkładzie aż do przekroczenia tej liczby. `perplexity` najpierw sprawdza słowa, a przy pierwszym prawdopodobieństwie 0 od razu zwraca `math.inf`.

Alternatywy:

- [generate_with_choices.py](alternatives/generate_with_choices.py) losuje przez `rng.choices` z wagami rozkładu po temperaturze. Zużywa inne liczby losowe niż rozwiązanie wzorcowe, ale słowa wypadają z tymi samymi częstościami, więc przechodzi testy;
- [with_temperature_in_logs.py](alternatives/with_temperature_in_logs.py) liczy softmax z ln *p* / *T* i przed potęgowaniem odejmuje największą wartość. Wynik jest taki sam, a bardzo mała temperatura, np. 0,001, nie zamienia wszystkich potęg w zero;
- [counts_with_defaultdict.py](alternatives/counts_with_defaultdict.py) liczy w zagnieżdżonych `defaultdict` i na końcu zamienia je na zwykłe słowniki.

## Pytania kontrolne

### 1. Dwie naprawy przy bigramach

Model bigramów widzi tylko jedno słowo wstecz. Po kropce kończy się każde zdanie raportu: nagłówek, objawy, naprawa i zakończenie. Po samej kropce model nie wie, które zdanie już napisał, więc po naprawie może dopisać kolejną naprawę, a po nagłówku od razu zakończenie. Model trigramów widzi słowo przed kropką, np. „silnik .” albo „baterię .”, i to słowo mówi, które zdanie właśnie się skończyło. Po polsku każde zdanie, które w raporcie stoi po kropce, zaczyna się innym słowem, więc trigramy wystarczają. Nagłówek też zaczyna się od „Robot”, jak zakończenie „Robot wrócił do pracy”, ale stoi na początku raportu, a nie po kropce. Po angielsku dwa zdania zaczynają się od „The”: objawy („The operator reported…”) i zakończenie („The robot is back at work.”). Po nagłówku model trigramów widzi kontekst „. the” i z niego może przeskoczyć do zakończenia, bez objawów i naprawy. Dlatego 29,3% angielskich raportów przy *n* = 3 jest źle zbudowanych, a przy *n* = 4 już żaden.

Dobra odpowiedź zawiera:

- wyjaśnienie, że kontekst to tylko *n* − 1 tokenów, a kropka kończy zdania każdego rodzaju;
- wskazanie, że słowo przed kropką rozstrzyga, gdzie w raporcie jest model;
- dwuznaczne „the” w angielskich szablonach jako przyczynę błędów przy *n* = 3.

### 2. Co zmienia temperatura

Temperatura zmienia, jak często wypadają słowa, które model zna. Przy *T* = 0 model zawsze wybiera to samo i pisze ten sam raport o robocie r-0005 (pierwszy numer w słowniku, bo wszystkie numery mają po jednym wystąpieniu). Przy *T* = 0,5 rzadkie naprawy i formy żeńskie prawie znikają: po „… silnik .” forma „zmniejszyłam” ma 0,022 zamiast 0,093. Przy *T* = 2 rzadkie słowa wypadają częściej, a model składa długie, powtarzające się listy objawów. Temperatura nie zmienia tego, czego model nie widział: słowo o prawdopodobieństwie 0 ma 0 przy każdej temperaturze, a kolejność słów od najczęstszego zostaje ta sama. Model przy niskiej temperaturze nie wie więcej, tylko częściej powtarza najczęstszy wzorzec.

Dobra odpowiedź zawiera:

- przesunięcie rozkładu w stronę częstych słów przy *T* < 1 i w stronę rzadkich przy *T* > 1;
- zera i kolejność słów jako to, czego temperatura nie zmienia;
- wniosek, że temperatura nie dodaje wiedzy o robotach.

### 3. Więcej nowych bigramów po polsku

Polski odmienia słowa. To samo słowo ma wiele form („robot”, „robota”, „robotowi”), a model n-gramowy liczy każdą formę jak osobne słowo. Polski tekst kursu ma 9216 form na 91 686 słów, a angielski 4168 form na 111 397 słów. Zliczenia rozkładają się więc na więcej rzadszych n-gramów i w nowym zdaniu więcej par słów jest nowych: 33,4% bigramów zdań testowych po polsku i 19,7% po angielsku. Swobodniejszy szyk polskiego zdania może to jeszcze zwiększać. [Lekcja 9.3](../../../modules/09_modern_ai/03_tokenization/README.pl.md) pokazuje, jak pomaga podział słów na części.

Dobra odpowiedź zawiera:

- odmianę jako przyczynę większej liczby form słów;
- to, że każda forma jest dla modelu osobnym słowem, więc dane są rzadsze;
- liczby form albo nowych bigramów z eksperymentu 3.

### 4. Perpleksja rośnie z *n*

Dłuższy kontekst pozwala modelowi zapamiętać zdania uczące: przy *n* = 5 po polsku perpleksja zdań uczących to 11,9, a przy *n* = 1 to 604,3. W zdaniach testowych większość dłuższych n-gramów jest jednak nowa (61,4% trigramów po polsku). Model daje mu wtedy tylko małe prawdopodobieństwo z wygładzania, *k* / (suma + *k* · |*V*|), więc perpleksja testowa rośnie: najniższa jest przy *n* = 2 (376,1), a przy *n* = 5 wynosi 2618,7. To przeuczenie z lekcji 7.2: model, który najlepiej pasuje do danych uczących, nie jest najlepszy na nowych danych, tak jak kNN przy *k* = 1.

Dobra odpowiedź zawiera:

- zapamiętywanie zdań uczących przy dużym *n*;
- nowe n-gramy w tekście testowym, którym zostaje tylko wygładzanie;
- powiązanie z przeuczeniem i z wyborem *n* na danych, których model nie widział.

### 5. Duży model a n-gramy

Duży model ma sieć neuronową zamiast tabeli zliczeń: słowa są wektorami, więc to, czego nauczył się o jednym kontekście, przenosi się na podobne. Ma uwagę, więc widzi tysiące wcześniejszych tokenów zamiast *n* − 1. Uczy się na ogromnych danych, a potem jest dostrajany na przykładach odpowiedzi i nagrodą z ocen ludzi. Z modelem n-gramowym dzieli to, że przewiduje rozkład następnego tokenu, pisze token po tokenie i losuje z temperaturą. Jego cel uczenia to logarytm perpleksji, a jego wiedza pochodzi wyłącznie z danych. Może więc tak samo napisać płynny tekst, który nie jest prawdziwy.

Dobra odpowiedź zawiera:

- co najmniej dwie różnice: sieć z wektorami słów, uwaga i długi kontekst, skala danych, dostrajanie nagrodą;
- co najmniej dwa podobieństwa: rozkład następnego tokenu, generowanie z temperaturą, perpleksja jako cel, wiedza tylko z danych.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, raporty źle zbudowane, 2000 raportów na ustawienie, ziarno *n*, polski / angielski | *n* = 1: 94,4% / 94,3%; *n* = 2: 91,5% / 90,8%; *n* = 3: 0% / 29,3%; *n* = 4 i 5: 0% / 0% |
| Eksperyment 2, słowo po „… silnik .” (*n* = 3): „nie” / „zmniejszyłem” / „zmniejszyłam” | *T* = 0,5: 0,562 / 0,413 / 0,022; *T* = 1: 0,464 / 0,397 / 0,093; *T* = 2: 0,345 / 0,319 / 0,154 |
| Eksperyment 3, słowa / formy słów / formy użyte raz, polski | 91 686 / 9216 / 43% |
| Eksperyment 3, słowa / formy słów / formy użyte raz, angielski | 111 397 / 4168 / 31% |
| Eksperyment 3, nowe w zdaniach testowych: słowa / bigramy / trigramy, polski / angielski | 3,5% / 33,4% / 61,4% oraz 1,1% / 19,7% / 49,8% |
| Eksperyment 3, perpleksja przy *k* = 0,001, *n* = 1–5, polski: uczące / testowe | 604,3 / 32,0 / 12,8 / 11,8 / 11,9 oraz 802,5 / 376,1 / 952,6 / 1949,0 / 2618,7 |
| Eksperyment 3, perpleksja przy *k* = 0,001, *n* = 1–5, angielski: uczące / testowe | 305,4 / 31,4 / 9,2 / 6,5 / 6,3 oraz 335,0 / 139,7 / 294,6 / 636,4 / 923,4 |
| Raporty z numerami zastąpionymi przez `<id>`, *k* = 0,01, *n* = 6: uczące / testowe | 1,41 / 1,49 |
| Czas działania notebooka | 12,5–12,7 s na wersję językową, razem z uruchomieniem jądra |
