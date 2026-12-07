[English](answers.md) | **Polski**

# Lekcja 6.5 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/06_uncertainty/05_value_of_information/README.pl.md).

## Część A

```python
EU_WITHOUT = -11.8
BEST_WITHOUT = "ramp"
EU_WITH = -6.4
VPI = 5.4
CHECK_WORTH_6_MIN = False
```

<!-- generated:vpi-table example=vpi_exercise lang=pl -->
| Stan | P(stan) | `ramp` | `lift` |
|---|---|---|---|
| `dry` | 0,7 | −4 | −12 |
| `slippery` | 0,3 | −30 | −12 |
| EU | | −11,8 | −12 |

Bez informacji: najlepsza akcja `ramp`, EU = −11,8.

Z informacją doskonałą najpierw poznajemy stan, a potem wybieramy najlepszą akcję dla tego stanu:

| Stan | P(stan) | Najlepsza akcja | Użyteczność |
|---|---|---|---|
| `dry` | 0,7 | `ramp` | −4 |
| `slippery` | 0,3 | `lift` | −12 |

EU z informacją = 0,7 · (−4) + 0,3 · (−12) = −6,4.

VPI = EU z informacją − EU bez informacji = −6,4 − (−11,8) = 5,4.
<!-- /generated -->

Bez informacji rampa daje 0,7 · (−4) + 0,3 · (−30) = −2,8 − 9 = −11,8, a winda zawsze −12, więc robot wybiera rampę. Z informacją przy suchej rampie jedzie rampą (−4), a przy śliskiej windą (−12): 0,7 · (−4) + 0,3 · (−12) = −2,8 − 3,6 = −6,4. Wartość informacji to −6,4 − (−11,8) = 5,4 minuty. Pytanie, na które odpowiedź przychodzi po 6 minutach, kosztuje więcej, niż jest warte, więc się nie opłaca. Robot lepiej zrobi, jadąc od razu rampą.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji. `value_of_information` pomija wartości o prawdopodobieństwie 0, dla których `decide` mogłoby zgłosić błąd. `best_test` przechodzi po testach w kolejności i zmienia wybór tylko przy ściśle większej nadwyżce.

Alternatywy:

- [vpi_with_a_comprehension.py](alternatives/vpi_with_a_comprehension.py) liczy sumę po wartościach zmiennej jednym wyrażeniem `sum(...)`;
- [best_test_with_max.py](alternatives/best_test_with_max.py) liczy nadwyżki wszystkich nieznanych testów i bierze `max` z kluczem. `max` zwraca pierwszy z równych elementów, więc reguła remisu zostaje zachowana.

## Pytania kontrolne

### 1. Dlaczego VPI nie jest ujemna

Z informacją agent może zawsze wybrać tę samą akcję co bez niej, więc średnio nie traci. Formalnie: średnia z najlepszych akcji dla każdego wyniku, Σ P(*x* | **e**) · max<sub>*a*</sub> EU(*a* | **e**, *x*), jest co najmniej taka jak najlepsza akcja dla średniej, max<sub>*a*</sub> Σ P(*x* | **e**) · EU(*a* | **e**, *x*) = EU(α | **e**). Konkretny wynik może jednak przynieść złą wiadomość. Przy czerwonej lampce najlepsza naprawa ma EU ≈ −79,2. Wynik „ładowarka zepsuta” obniża ją do ok. −90,9, a wynik „ładowarka sprawna” podnosi do −50. Średnio, z wagami prawdopodobieństw obu wyników, zysk to 22,6 minuty.

Dobra odpowiedź zawiera:

- że z informacją można wybrać to samo co bez niej, więc średnio się nie traci (albo nierówność średniej z maksimów i maksimum średniej);
- że pojedynczy wynik może obniżyć oczekiwaną użyteczność, a nieujemna jest tylko średnia.

### 2. Test baterii przy wszystkich czterech objawach

Przy wszystkich czterech objawach najlepszy jest pełny serwis i zostaje najlepszy bez względu na wynik testu baterii. Gdy bateria jest zużyta, wolna jazda i gorący silnik wskazują jeszcze na przeciążenie. Gdy jest sprawna, usterka zasilania wskazuje na ładowarkę, a silnik też jest pewnie przeciążony. W obu przypadkach robot ma najpewniej dwie usterki, a pojedyncza tania naprawa usunie tylko jedną. Wynik testu nie zmienia decyzji, więc nie jest wart nic, choć nie wiemy, czy bateria jest zużyta (eksperyment 1).

Dobra odpowiedź zawiera:

- że decyzja jest taka sama przy obu wynikach testu;
- wniosek: informacja jest warta tylko tyle, ile może zmienić decyzję, a nie tyle, ile zmniejsza niewiedzę.

### 3. Dwa testy warte coś tylko razem

Przykład: robot ma dojechać do jednej z dwóch ramp, a otwarta jest ta, którą wskazuje parzystość dwóch niezależnych przełączników: rampa A, gdy oba są w tej samej pozycji, rampa B, gdy w różnych. Każdy przełącznik jest włączony z prawdopodobieństwem 0,5. Znajomość jednego przełącznika nie mówi nic o parzystości, więc każdy test osobno jest wart 0. Znajomość obu wskazuje otwartą rampę z pewnością. Krótkowzroczny wybór liczy wartość każdego testu osobno, widzi 0 mniej koszt, czyli wynik ujemny, i nie robi żadnego testu. Para testów by się opłaciła, ale tego nie zauważy. W sieci diagnostyki z lekcji taki przypadek nie występuje (eksperyment 4), choć pary warte razem więcej niż osobno są częste.

Dobra odpowiedź zawiera:

- przykład, w którym tylko obie zmienne razem mówią coś o decyzji (zależność typu „albo-albo”, parzystość);
- że krótkowzroczny wybór przerwie testowanie, bo żaden test osobno nie pokrywa kosztu.

### 4. Test, który się myli

Jest wart co najwyżej tyle co test doskonały, zwykle mniej. Kto zna prawdziwą wartość zmiennej, może podjąć każdą decyzję, którą mógłby podjąć znający wynik zawodnego testu. Mógłby nawet sam „zepsuć” swoją wiedzę, dodając losowe błędy. Wartość zawodnego testu liczy się tym samym wzorem, tylko zmienną jest wynik testu, który zależy od stanu baterii tak jak objaw w sieci. Gdy błędy testu nie zmieniają żadnej decyzji, obie wartości są równe.

Dobra odpowiedź zawiera:

- że test zawodny jest wart nie więcej niż doskonały;
- uzasadnienie: z wiedzy doskonałej można zrobić wszystko, co z wiedzy zawodnej;
- że liczy się go tym samym wzorem, ze zmienną „wynik testu”.

### 5. Jazda próbna obok ludzi

Dopisanie minut do kosztu udaje, że ryzyko dla ludzi da się wymienić na czas serwisanta, a ponoszą je inne osoby, które nie wybierają testu. Lepiej traktować bezpieczeństwo jako ograniczenie: jazda próbna tylko w wydzielonym miejscu albo pod nadzorem. W ramach tego ograniczenia można dalej liczyć wartość testu. Zasady ustala osoba odpowiedzialna za bezpieczeństwo w magazynie, a nie model. Bywa też odwrotnie: niektóre testy są obowiązkowe bez względu na ich wartość informacji, bo wymagają ich przepisy.

Dobra odpowiedź zawiera:

- że ryzyka dla ludzi nie da się po prostu przeliczyć na minuty i że ponoszą je inni;
- ograniczenie (gdzie i kiedy wolno testować) zamiast samego kosztu;
- kto ustala zasady.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, VPI testów (silnik / jazda / bateria / ładowarka / ładowanie): bez objawów | 0 / 0,5 / 7,6 / 2,3 / 0; żaden test się nie opłaca |
| Eksperyment 1, czerwona lampka | 4,5 / 0 / 21,7 / 22,6 / 0; najlepszy `test_charger` (nadwyżka 12,6) |
| Eksperyment 1, lampka i wolne ładowanie | 4,6 / 0 / 66,9 / 68 / —; najlepszy `test_charger` (nadwyżka 58) |
| Eksperyment 1, wolna jazda | 0 / — / 28,6 / 7,7 / 1,6; najlepszy `test_battery` (nadwyżka 18,6) |
| Eksperyment 1, wolna jazda i gorący silnik | — / — / 4,2 / 1,6 / 0; żaden test się nie opłaca |
| Eksperyment 1, wszystkie cztery objawy | — / — / 0 / 0 / —; żaden test się nie opłaca |
| Eksperyment 2, przed pierwszym testem (lampka, normalna jazda): VPI − koszt | silnik 1 − 2; bateria 21,9 − 10; ładowarka 15,2 − 10; ładowanie 0 − 15 |
| Eksperyment 2, po teście baterii (zużyta) | silnik 0 − 2; ładowarka 1,7 − 10; ładowanie 0 − 15; naprawa: `replace_battery` |
| Eksperyment 3, 605 robotów: bez testów | 47,5 min straty, 0 min testów, usterka zostaje u 15,0% robotów |
| Eksperyment 3, testy wybierane przez `best_test` | 33,4 min straty, w tym 9,4 min testów; usterka zostaje u 3,5% |
| Eksperyment 3, wszystkie testy | 57,3 min straty, w tym 37 min testów; usterka zostaje u 1,0% |
| Eksperyment 3, pierwszy test w strategii z `best_test` | brak testu 305, `test_battery` 153, `test_charger` 147 |
| Eksperyment 3, roboty bez testu w strategii z `best_test` | wszystkie 305 jeżdżą wolno bez czerwonej lampki |
| Eksperyment 4, czerwona lampka | test baterii 21,7; test ładowania 0; oba razem 37,4 |
| Eksperyment 4, 81 zestawów objawów | 134 pary testów warte razem więcej niż osobno; 0 zestawów, w których opłaca się tylko para |
| Eksperyment 5, koszty domyślne | jak w eksperymencie 3 |
| Czas wykonania notebooka | ok. 15 s na wersję językową |

W eksperymencie 3 wszystkie testy prawie zawsze prowadzą do właściwej naprawy, ale 37 minut testów na każdego robota to więcej, niż kosztują pomyłki strategii z `best_test`. Bez testu zostają wszystkie roboty, które jeżdżą wolno, a lampka im nie świeci. Najczęstszą przyczyną jest u nich przeciążenie silnika, a jego naprawa, zmniejszenie ładunku, jest tania. Żaden test nie zmienia tej decyzji na tyle często, żeby pokryć swój koszt.
