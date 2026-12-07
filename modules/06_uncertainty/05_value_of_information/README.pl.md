[English](README.md) | **Polski**

# Lekcja 6.5 — Wartość informacji

**Opcjonalna** · Wymagania: 6.3 Decyzje przy niepewności (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- policzysz wartość informacji doskonałej (VPI) dla decyzji z dwoma stanami i dla decyzji o naprawie robota;
- wyjaśnisz, dlaczego informacja jest warta tyle, ile może zmienić decyzję, i dlaczego jej wartość nie jest ujemna;
- porównasz wartość testu z jego kosztem i zdecydujesz, czy go zrobić;
- opiszesz krótkowzroczny wybór testów i jego ograniczenia;
- zaimplementujesz wartość informacji i wybór najlepszego testu na sieci diagnostyki.

## Problem

Serwisant stoi przy robocie, któremu świeci czerwona lampka. Wie już, jak wybrać naprawę przy niepewności: przy samej lampce najbardziej opłaca się wymiana baterii. Zanim jednak cokolwiek naprawi, może coś sprawdzić. Zmierzenie temperatury silnika zajmuje 2 minuty, jazda próbna 5, test baterii i test ładowarki po 10, a test ładowania 15. Każdy test kosztuje czas, a jego wynik może zmienić decyzję o naprawie. Który test zrobić? A może żaden?

Zrobienie wszystkich testów prawie zawsze prowadzi do właściwej naprawy, ale kosztuje 42 minuty na każdego robota. Brak testów nic nie kosztuje, ale część robotów dostanie złą naprawę i straci zmianę. Potrzebna jest miara, która powie, ile jest wart wynik testu, zanim go poznamy.

Jeśli robiłeś lekcję 5.3: system ekspertowy pytał tylko o obserwacje potrzebne do badanej reguły, w kolejności reguł z pliku. Nie liczył, ile odpowiedź jest warta ani ile kosztuje jej zdobycie. Wartość informacji wybiera pytanie na podstawie liczb: najpierw to, którego wartość najbardziej przewyższa jego koszt.

## Intuicja

Bezpieczna trasa zajmuje 9 minut. Skrót zajmuje 5 minut, gdy jest przejezdny, i 20 minut, gdy jest zablokowany, a zablokowany jest w 20% kursów. Bez dodatkowej wiedzy robot wybiera skrót i traci średnio 8 minut.

Załóżmy, że przy strefie załadunku wisi kamera, która pokazuje, czy skrót jest wolny. Gdy jest wolny (80% kursów), robot jedzie skrótem w 5 minut. Gdy jest zablokowany (20%), jedzie bezpieczną trasą w 9 minut. Średnio to 0,8 · 5 + 0,2 · 9 = 5,8 minuty. Spojrzenie na kamerę oszczędza więc średnio 8 − 5,8 = 2,2 minuty na kurs. Jeśli sprawdzenie kamery zajmuje 1 minutę, opłaca się. Jeśli 3 minuty, nie.

Kamera jest coś warta tylko dlatego, że czasem zmienia decyzję: przy zablokowanym skrócie robot wybiera inną trasę. Gdyby skrót był zawsze lepszy, nawet zablokowany, obraz z kamery nie byłby wart nic.

## Wartość informacji doskonałej

Agent zna obserwacje **e** i ma podjąć decyzję. Gdyby zdecydował od razu, wybrałby najlepszą akcję α o oczekiwanej użyteczności EU(α | **e**) (lekcja 6.3). Może jednak najpierw poznać dokładną wartość zmiennej *X*. Gdyby poznał *X* = *x*, wybrałby najlepszą akcję α<sub>*x*</sub> przy obserwacjach **e** i *X* = *x*. Przed testem nie wie, jaki będzie wynik, więc uśrednia po możliwych wynikach, ważąc je ich prawdopodobieństwem przy tym, co już wie:

$$VPI_{\mathbf{e}}(X) = \sum_{x} P(X = x \mid \mathbf{e}) \cdot EU(\alpha_x \mid \mathbf{e}, X = x) \;-\; EU(\alpha \mid \mathbf{e}).$$

To **wartość informacji doskonałej** (ang. *value of perfect information*, VPI). Informacja jest „doskonała”, bo test pokazuje prawdziwą wartość *X* bez błędów. Wagi to P(*X* = *x* | **e**), a nie P(*X* = *x*). Usterka ładowarki ma prawdopodobieństwo a priori 0,02, ale przy czerwonej lampce i wolnym ładowaniu jest dużo częstsza, a jej test jest wart dużo więcej.

Na sieci diagnostyki rozkład zmiennej przy obserwacjach liczy wyliczanie z lekcji 6.2, a najlepszą naprawę przy obserwacjach wybiera reguła z lekcji 6.3. W kodzie te dwie rzeczy przychodzą jako funkcje: `ask(network, variable, evidence)` i `decide(evidence)`.

## Informacja jest warta tyle, ile może zmienić decyzję

Przy wszystkich czterech objawach najlepszą naprawą jest pełny serwis. Test baterii mógłby pokazać, że bateria jest zużyta albo sprawna, ale w obu przypadkach najlepszy zostaje pełny serwis. Oczekiwana użyteczność po teście jest więc taka sama jak bez niego, a VPI = 0, choć nie wiemy, czy bateria jest zużyta.

Ogólnie:

- **VPI nie jest ujemna.** Agent z informacją może zawsze wybrać tę samą akcję co bez niej, więc średnio nie traci. Konkretny wynik może przynieść złą wiadomość i obniżyć oczekiwaną użyteczność, ale średnio po wszystkich wynikach wiedza nie szkodzi.
- **VPI = 0, gdy żaden możliwy wynik nie zmienia decyzji.**
- **VPI jest duża, gdy decyzja jest niepewna i wynik może ją zmienić**, a pomyłka dużo kosztuje. Przy czerwonej lampce test ładowarki jest wart 22,6 minuty: gdy ładowarka jest zepsuta, lepiej ją naprawić, a gdy jest sprawna, wymienić baterię.

## Koszt testu i wybór testu

Test o koszcie *c* opłaca się, gdy VPI > *c*. Serwisant z kilkoma testami może wybrać ten o największej nadwyżce VPI − *c*, jeśli jest dodatnia, poznać wynik, policzyć wartości pozostałych testów od nowa i powtarzać, aż żaden test się nie opłaca. Wtedy podejmuje decyzję.

To **krótkowzroczny** (ang. *myopic*) wybór testów. Każdą decyzję o teście podejmuje tak, jakby to miał być ostatni test. Jest prosty i często działa dobrze: w eksperymencie 3 na 605 robotach traci średnio 33,4 minuty na robota (w tym 9,4 minuty testów), podczas gdy decyzja bez testów traci 47,5 minuty, a robienie wszystkich testów 57,3 minuty.

### Pseudokod

```
funkcja VALUE-OF-INFORMATION(sieć, e, X, ask, decide):
    teraz ← EU z decide(e)
    później ← 0
    dla każdej pary (x, p) w ask(sieć, X, e):
        później ← później + p · EU z decide(e ∪ {X = x})
    zwróć później − teraz

funkcja BEST-TEST(sieć, e, testy, ask, decide):
    najlepszy ← brak
    dla każdego testu (nazwa, X, koszt) w kolejności:
        jeśli X jest w e: pomiń
        nadwyżka ← VALUE-OF-INFORMATION(sieć, e, X, ask, decide) − koszt
        jeśli nadwyżka > 0 i (najlepszy to brak albo nadwyżka > nadwyżka najlepszego):
            najlepszy ← (nazwa, nadwyżka)
    zwróć najlepszy
```

Remis rozstrzyga kolejność testów: wygrywa pierwszy.

## Ograniczenia krótkowzroczności

Wartości testów się nie sumują. Przy samej czerwonej lampce test ładowania jest wart 0: wolne ładowanie zdarza się i przy zużytej baterii, i przy usterce ładowarki, więc samo nie zmienia decyzji. Test baterii jest wart 21,7 minuty. Oba testy razem są jednak warte 37,4 minuty, czyli więcej niż suma (eksperyment 4). Gdy wiadomo już coś o baterii, wolne ładowanie wskazuje na ładowarkę albo ją wyklucza.

Krótkowzroczny wybór po każdym wyniku liczy wartości od nowa, więc w takiej sytuacji niczego nie traci: najpierw zrobi test baterii, a potem sprawdzi, czy test ładowania jest teraz coś wart. Gorzej, gdy żaden test osobno się nie opłaca, a dwa razem tak. Wtedy krótkowzroczny wybór kończy testowanie za wcześnie. W tej sieci i przy tych kosztach taki przypadek nie występuje: eksperyment 4 przeszukuje wszystkie 81 zestawów objawów i żadnego nie znajduje. W innych problemach się zdarza. Wtedy trzeba oceniać całe ciągi testów, a takich ciągów jest wykładniczo wiele.

## Ograniczenia

- **Informacja doskonała a niedoskonała.** Test w tej lekcji pokazuje prawdziwą wartość zmiennej. Prawdziwy test może się mylić. Taki test jest wart co najwyżej tyle, ile test doskonały. Jego wartość liczy się tym samym wzorem, tyle że *X* to wynik testu, a nie sama usterka. Tak działa pomiar temperatury: `motor_hot` to zawodny objaw przeciążenia silnika.
- **Krótkowzroczność.** Wybór testu po teście może przeoczyć testy, które opłacają się tylko razem (sekcja wyżej).
- **Liczby modelu.** VPI zależy od tablic sieci i kosztów napraw. Gdy liczby są złe, wartości testów też są złe.
- **Kto płaci za test.** Tu test kosztuje tylko minuty serwisanta. Jazda próbna obok ludzi albo zatrzymanie linii kosztuje też innych, a niektóre testy robi się obowiązkowo, bez względu na ich wartość informacji, np. ze względów bezpieczeństwa.

## Prześledź ręcznie

### Przykład rozwiązany: kamera przy skrócie

Robot wybiera między bezpieczną trasą a skrótem z lekcji 6.3. Kamera pokazuje, czy skrót jest wolny:

<!-- generated:vpi-table example=vpi_worked lang=pl -->
| Stan | P(stan) | `safe` | `shortcut` |
|---|---|---|---|
| `open` | 0,8 | −9 | −5 |
| `blocked` | 0,2 | −9 | −20 |
| EU | | −9 | −8 |

Bez informacji: najlepsza akcja `shortcut`, EU = −8.

Z informacją doskonałą najpierw poznajemy stan, a potem wybieramy najlepszą akcję dla tego stanu:

| Stan | P(stan) | Najlepsza akcja | Użyteczność |
|---|---|---|---|
| `open` | 0,8 | `shortcut` | −5 |
| `blocked` | 0,2 | `safe` | −9 |

EU z informacją = 0,8 · (−5) + 0,2 · (−9) = −5,8.

VPI = EU z informacją − EU bez informacji = −5,8 − (−8) = 2,2.
<!-- /generated -->

Bez informacji wygrywa skrót, ale w stanie `blocked` traci 20 minut. Z informacją robot unika tej straty i wybiera bezpieczną trasę. Ta zmiana decyzji w jednym stanie daje całą wartość informacji: 0,2 · (20 − 9) = 2,2 minuty.

### Twoja kolej

Robot zjeżdża z antresoli rampą albo windą. Po myciu podłogi rampa bywa śliska: z prawdopodobieństwem 0,3. Zjazd suchą rampą zajmuje 4 minuty, a śliską 30 minut, bo robot jedzie bardzo wolno. Winda zawsze zajmuje 12 minut. Robot może zapytać system sprzątania, czy rampa jest teraz śliska:

<!-- generated:vpi-table example=vpi_exercise lang=pl show=inputs -->
| Stan | P(stan) | `ramp` | `lift` |
|---|---|---|---|
| `dry` | 0,7 | −4 | −12 |
| `slippery` | 0,3 | −30 | −12 |
<!-- /generated -->

Wpisz w `task.py`:

- `EU_WITHOUT` i `BEST_WITHOUT`: najlepszą oczekiwaną użyteczność bez pytania i akcję, która ją daje (`"ramp"` albo `"lift"`);
- `EU_WITH`: oczekiwaną użyteczność z informacją doskonałą;
- `VPI`: wartość informacji;
- `CHECK_WORTH_6_MIN`: czy pytanie się opłaca, jeśli odpowiedź przychodzi po 6 minutach (`True` albo `False`).

## Własności

| | Wartość informacji doskonałej |
|---|---|
| Wynik | oczekiwany zysk z poznania zmiennej przed decyzją |
| Znak | VPI ≥ 0 |
| VPI = 0 | gdy żaden możliwy wynik nie zmienia najlepszej decyzji |
| Wagi | P(*X* = *x* \| **e**), nie P(*X* = *x*) |
| Dwa testy | wartości się nie sumują: para może być warta więcej albo mniej niż suma |
| Koszt jednego VPI | jedno zapytanie o rozkład *X* i jedna decyzja dla każdej wartości *X* oraz jedna bez *X* |
| Wybór testu | krótkowzroczny: największa dodatnia nadwyżka VPI − koszt, przy remisie pierwszy test |

## Częste błędy

1. **Zapomniana decyzja bez informacji.** `value_of_information` zwraca oczekiwaną użyteczność z informacją i nie odejmuje oczekiwanej użyteczności decyzji podjętej teraz. Wynik jest wtedy ujemny albo nie ma sensu, a informacja, która niczego nie zmienia, nie jest warta 0.
2. **Równe wagi.** `value_of_information` traktuje obie wartości zmiennej jednakowo, zamiast ważyć je prawdopodobieństwem.
3. **Rozkład a priori zamiast rozkładu przy obserwacjach.** `value_of_information` pyta o P(*X*) bez obserwacji. Przy czerwonej lampce i wolnym ładowaniu zaniża wtedy szansę usterki ładowarki i źle wycenia jej test.
4. **Zapomniany koszt.** `best_test` porównuje same VPI. Poleca wtedy testy, które kosztują więcej, niż są warte.
5. **Zawsze jeszcze jeden test.** `best_test` zwraca najlepszy test, nawet gdy jego nadwyżka jest ujemna. Serwisant nigdy nie przestaje testować, dopóki ma co testować.
6. **Zmiana obserwacji.** `value_of_information` wpisuje wartość zmiennej do słownika `evidence`, który dostała. Wywołujący, np. `best_test` przy następnym teście, widzi wtedy zmienną, której nikt nie zbadał.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Oczekiwane użyteczności to minus minuty, więc są ujemne. Liczby zapisz z kropką dziesiętną, zaokrąglone do jednego miejsca po przecinku. Testy przyjmują błąd do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje według pseudokodu:

- `value_of_information(network, evidence, variable, ask, decide)`: VPI zmiennej `variable` przy obserwacjach `evidence`;
- `best_test(network, evidence, tests, ask, decide)`: krotka (nazwa testu, VPI − koszt) dla testu o największej dodatniej nadwyżce albo `None`, gdy żaden test się nie opłaca. Pomiń testy zmiennych, które są już w `evidence`. Przy remisie wygrywa test pierwszy w `tests`.

`evidence` to słownik {zmienna: `True` albo `False`}. `ask(network, variable, evidence)` zwraca {`True`: *p*, `False`: 1 − *p*}, tak jak `enumeration_ask` z lekcji 6.2. `decide(evidence)` zwraca krotkę (najlepsza akcja, jej oczekiwana użyteczność), tak jak `best_action` z lekcji 6.3. `tests` to słownik {nazwa testu: (zmienna, koszt w minutach)}. Żadna z funkcji nie zmienia `evidence`.

Testy sprawdzają:

- `value_of_information` na decyzjach z dwoma stanami (w tym takiej, w której informacja nic nie zmienia) i na sieci diagnostyki dla kilku zestawów objawów;
- że VPI zgadza się z wersją wzorcową, także dla losowych obserwacji, a więc nie jest ujemna;
- że wagi to prawdopodobieństwa przy obserwacjach: przypadki, w których obserwacje mocno zmieniają szansę usterki;
- `best_test`: najlepszy test, który nie jest najtańszy, pominięcie znanej zmiennej, brak testu wartego swojego kosztu, test tańszy i droższy od swojej wartości, pusta lista testów i remis w obu kolejnościach;
- że obie funkcje nie zmieniają `evidence`.

`task.py` nie importuje `introai.probability.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/06_uncertainty/05_value_of_information
```

Zacznij od `value_of_information`, potem napisz `best_test`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego przy wszystkich czterech objawach test baterii jest wart 0.
- Potrafisz wyjaśnić, dlaczego robienie wszystkich testów traci więcej minut niż brak testów, choć rzadziej zostawia usterkę.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Wartości o prawdopodobieństwie 0.** Testy nie używają zmiennych, których któraś wartość jest niemożliwa przy obserwacjach. `decide` mogłoby wtedy zgłosić błąd, a wersja wzorcowa takie wartości pomija.
- **Tego, czy koszty mają sens.** Koszty testów i napraw są przykładowe. Co się dzieje przy innych kosztach, sprawdzisz w eksperymencie 5.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego test może być wart 0.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.probability.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Ile jest wart każdy test przy różnych objawach.
2. Kiedy przestać testować: jeden robot, test po teście.
3. Trzy strategie na 605 robotach: bez testów, testy wybierane przez `best_test` i wszystkie testy.
4. Testy warte więcej razem niż osobno i przeszukanie wszystkich zestawów objawów.
5. Twoja kolej: własne koszty testów.

## Pytania kontrolne

1. Dlaczego wartość informacji doskonałej nie może być ujemna? Czy konkretny wynik testu może obniżyć oczekiwaną użyteczność?
2. Przy wszystkich czterech objawach test baterii jest wart 0, choć nie wiemy, czy bateria jest zużyta. Dlaczego?
3. Podaj przykład dwóch testów, z których każdy osobno jest wart 0, a razem są warte dużo. Co zrobi wtedy krótkowzroczny wybór testów?
4. Test baterii czasem się myli. Czy taki test jest wart więcej, czy mniej niż test, który się nie myli? Dlaczego?
5. Jazda próbna sprawdza robota w ruchu, ale robot jedzie wtedy obok ludzi. Jak włączyć to do decyzji o teście? Czy wystarczy dopisać do kosztu kilka minut?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: value_of_information</summary>

Policz `now = decide(evidence)[1]`. Potem dla każdej pary `value, p` z `ask(network, variable, evidence).items()` dodaj `p * decide({**evidence, variable: value})[1]`. Wynik to ta suma minus `now`. Zapis `{**evidence, variable: value}` tworzy nowy słownik i nie zmienia `evidence`.

</details>

<details>
<summary>Podpowiedź 2: best_test</summary>

Zacznij od `best = None`. Dla każdej pary `name, (variable, cost)` z `tests.items()` pomiń zmienne, które są w `evidence`, a dla pozostałych policz `net = value_of_information(...) - cost`. Zastąp `best` krotką `(name, net)`, gdy `net > 0` i (`best is None` albo `net > best[1]`).

</details>

<details>
<summary>Podpowiedź 3: część A</summary>

Bez informacji policz oczekiwaną użyteczność rampy i windy i weź większą. Z informacją dla każdego stanu weź lepszą z dwóch akcji w tym stanie i uśrednij te wartości z wagami 0,7 i 0,3. VPI to różnica.

</details>

## Co zapamiętać

- Informacja jest warta tyle, o ile średnio poprawia decyzję: VPI = Σ P(*x* | **e**) · EU(α<sub>*x*</sub>) − EU(α).
- VPI nie jest ujemna i jest równa 0, gdy żaden wynik nie zmienia decyzji, nawet jeśli wynik jest nieznany.
- Test opłaca się, gdy jego VPI jest większa niż jego koszt.
- Krótkowzroczny wybór testów jest prosty i często dobry, ale wartości testów się nie sumują i para testów może być warta więcej niż każdy osobno.
- Robienie wszystkich testów nie jest najostrożniejsze: kosztuje więcej, niż daje.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/06_uncertainty/05_value_of_information/](../../../solutions/06_uncertainty/05_value_of_information/).
- W lekcji 6.6 klasyfikator uczy się rozpoznawać naprawę z danych o robotach zamiast z gotowej sieci.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 16.6 (wartość informacji, jej własności, agent zbierający informacje, zbieranie informacji z wyprzedzeniem).
- R. A. Howard, „Information value theory”, *IEEE Transactions on Systems Science and Cybernetics* 2(1), 1966, s. 22–26.
