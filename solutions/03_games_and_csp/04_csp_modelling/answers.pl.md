[English](answers.md) | **Polski**

# Lekcja 3.4 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/03_games_and_csp/04_csp_modelling/README.pl.md).

## Część A

Odpowiedź:

```python
DOMAIN_SIZES = {"A": 3, "B": 8, "C": 6}
VIOLATIONS = ["ramp", "none", "hours", "order", "cold", "forklift"]
```

**Dziedziny.** Dzień trwa od 8:00 do 12:00.

| Dostawa | Rampy | Starty | Wartości |
|---|---|---|---|
| A (2 h, chłodzona) | tylko R1 | 8, 9, 10 | 1 · 3 = 3 |
| B (1 h) | R1, R2 | 8, 9, 10, 11 | 2 · 4 = 8 |
| C (2 h) | R1, R2 | 8, 9, 10 | 2 · 3 = 6 |

Najczęstsza pomyłka to start o 11 dla dostawy dwugodzinnej (skończyłaby się o 13) albo pominięcie startu o 10, po którym dostawa kończy się dokładnie o 12.

**Plany.**

| Plan | Odpowiedź | Dlaczego |
|---|---|---|
| 1 | `"ramp"` | A zajmuje R1 od 8 do 10, a B stoi przy R1 od 9 do 10 |
| 2 | `"none"` | B (9–10) i C (10–12) przy R2 się stykają, wózek W kończy B o 10 i zaczyna C o 10, a A kończy się o 10, dokładnie wtedy, gdy zaczyna się C |
| 3 | `"hours"` | C zaczyna się o 11 i trwa 2 godziny, więc skończyłaby się o 13 |
| 4 | `"order"` | A kończy się o 11, a C zaczyna o 10 |
| 5 | `"cold"` | A jest chłodzona, a stoi przy R2 |
| 6 | `"forklift"` | B (10–11 przy R1) i C (10–12 przy R2) potrzebują wózka W w tym samym czasie |

W planie 6 B przy R1 zaczyna się o 10, dokładnie wtedy, gdy A się kończy, więc reguła rampy jest spełniona. To dobry sprawdzian, czy styk nie jest liczony jako kolizja.

## Część B

Rozwiązanie wzorcowe buduje dziedziny w dwóch pętlach, po rampach i po startach, i pomija rampy bez chłodzenia dla dostaw chłodzonych. Ograniczenia powstają w pętli po parach dostaw: ograniczenie `"ramp"` dla każdej pary, `"forklift"` dla par z tym samym wózkiem, a na końcu `"order"` dla par z listy kolejności. Pomocnicza funkcja `apart(da, db)` buduje relację „nie nakładają się” dla dwóch czasów trwania, więc lambda nie łapie zmiennej z pętli.

Alternatywy:

- [combined_relation.py](alternatives/combined_relation.py) ma jedno ograniczenie na parę dostaw, które sprawdza naraz rampę, wózek i kolejność. Graf ograniczeń jest ten sam, zmienia się tylko podział reguł na ograniczenia.
- [busy_hours_sets.py](alternatives/busy_hours_sets.py) opisuje dostawę zbiorem zajętych godzin i sprawdza nakładanie się jako przecięcie zbiorów. Dziedziny filtruje z iloczynu wszystkich ramp i godzin i zwraca je jako zbiory, więc kolejność wartości jest przypadkowa.

## Pytania kontrolne

### 1. Rampa i start jako jedna zmienna

Reguła rampy mówi: jeśli dwie dostawy stoją przy tej samej rampie, ich godziny się nie nakładają. Dotyczy więc rampy i startu jednej dostawy oraz rampy i startu drugiej. Przy osobnych zmiennych na rampę i na start to ograniczenie na cztery zmienne, a nie na dwie. Gdy wartością dostawy jest para (rampa, start), ta sama reguła łączy tylko dwie zmienne. Podobnie reguły wózka i kolejności. Cena to większe dziedziny: liczba ramp razy liczba startów.

Dobra odpowiedź zawiera:

- obserwację, że reguła rampy potrzebuje i rampy, i godzin obu dostaw;
- wniosek, że przy dwóch zmiennych na dostawę ograniczenie miałoby cztery zmienne;
- koszt połączenia: większą dziedzinę.

### 2. Pełny graf ograniczeń

Każda para dostaw może kolidować, bo każde dwie mogą trafić na tę samą rampę. Problem nie rozpada się więc na niezależne części, a każda decyzja może ograniczać każdą inną. W lekcji 3.5 oznacza to, że po każdym przypisaniu forward checking przegląda wszystkie pozostałe dostawy, a heurystyka stopnia nie rozróżnia dostaw, bo każda ma tylu samo sąsiadów.

Dobra odpowiedź zawiera:

- przyczynę: reguła rampy dotyczy każdej pary;
- wniosek, że problemu nie da się podzielić na niezależne części.

### 3. Przerwa obiadowa i wspólna rampa

Przerwa obiadowa dotyczy jednej dostawy naraz, więc jest regułą unarną: z dziedziny każdej dostawy usuwamy starty, przy których godziny [*s*, *s* + *d*) zachodzą na 12:00–13:00, czyli te z *s* < 13 i *s* + *d* > 12. Warunek „D3 i D5 przy tej samej rampie” dotyczy dwóch dostaw, więc to nowe ograniczenie binarne, na przykład `Constraint(("D3", "D5"), lambda x, y: x[0] == y[0], "same ramp")`.

Dobra odpowiedź zawiera:

- przerwę jako zawężenie dziedzin z poprawnym warunkiem nakładania się;
- wspólną rampę jako ograniczenie binarne na parze D3, D5.

### 4. Osiem hetmanów: 8<sup>8</sup> zamiast C(64, 8)

Model „kolumna → wiersz” z góry stawia w każdej kolumnie dokładnie jednego hetmana. W przestrzeni nie ma więc ustawień z dwoma hetmanami w jednej kolumnie, a każde z nich i tak byłoby złe. Przestrzeń maleje z 4 426 165 368 do 16 777 216, ponad 260 razy, a ograniczenie „różne kolumny” znika, bo spełnia je sam model.

Dobra odpowiedź zawiera:

- regułę „jeden hetman w kolumnie” wbudowaną w wybór zmiennych;
- porównanie wielkości przestrzeni;
- wniosek, że dobry model usuwa część ograniczeń, zamiast je sprawdzać.

### 5. 810 ograniczeń sudoku

Grup jest 27 (wiersze, kolumny, kwadraty), w każdej 9 pól, czyli C(9, 2) = 36 par. Razem 972 pary, ale para pól z jednego wiersza i jednego kwadratu należy do dwóch grup, podobnie para z jednej kolumny i jednego kwadratu. Takich par jest 2 · 9 · 3 · 3 = 162: w każdym z 9 kwadratów są 3 wiersze po 3 pary i 3 kolumny po 3 pary. Zostaje 972 − 162 = 810. Ten sam wynik daje liczenie sąsiadów: każde pole ma ich 20, a 81 · 20 / 2 = 810.

Dobra odpowiedź zawiera:

- 27 grup po 36 par;
- odjęcie par liczonych dwa razy albo rachunek przez 20 sąsiadów.

## Eksperymenty

Wyniki implementacji wzorcowej. Czasy zależą od komputera.

| Problem | Zmienne | Ograniczenia | Pełne przypisania |
|---|---|---|---|
| mapa, 4 kolory | 16 | 34 | 4,29 · 10<sup>9</sup> |
| 8 hetmanów | 8 | 28 | 1,68 · 10<sup>7</sup> |
| sudoku `medium` | 81 | 810 | 2,47 · 10<sup>54</sup> |
| dzień `mini` | 3 | 5 | 144 |
| dzień `small` | 8 | 33 | 8,40 · 10<sup>8</sup> |
| dzień `overbooked` | 9 | 41 | 5,88 · 10<sup>9</sup> |
| dzień `peak` | 16 | 127 | 2,63 · 10<sup>21</sup> |

- **Eksperyment 1.** „Wygeneruj i sprawdź” na `mini` sprawdza 144 przypisania i znajduje 4 plany: A zawsze stoi przy R1 od 8, B przy R2 o 8 albo 9, a C o 10 przy R1 albo R2. Jedno sprawdzenie przypisania dnia `small` trwa około 4 µs, więc wszystkie zajęłyby około godziny. Dzień `peak` ma tylko dwa razy więcej dostaw, ale jego przestrzeń jest 3 · 10<sup>12</sup> razy większa, bo rozmiar rośnie wykładniczo z liczbą zmiennych. Godzina więcej to w każdej dziedzinie o jeden start więcej przy każdej rampie.
- **Eksperyment 2.** Solver znajduje plan dnia `small` po 398 sprawdzeniach ograniczeń, a dnia `peak` po 2 397. Wypełnienie co do godziny widać po tym, że przy żadnej rampie nie ma przerwy. Plan `peak` nie jest jedyny: rampy R2, R3 i R4 niczym się nie różnią, więc zamiana całych wierszy daje kolejne poprawne plany.
- **Eksperyment 3.** Dostawy chłodzone trwają razem 9 godzin, a jedyna rampa z chłodzeniem jest czynna 8. Solver dowodzi braku planu po 3 109 sprawdzeniach, choć pełnych przypisań jest 5,88 · 10<sup>9</sup>. Z chłodzeniem przy R2 plan znajduje się po 485 sprawdzeniach. Dłuższy dzień (`closes=15`) też wystarcza, bo R1 ma wtedy 9 godzin.
