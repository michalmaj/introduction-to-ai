[English](README.md) | **Polski**

# Lekcja 3.5 — Backtracking z heurystykami i forward checking

**Core** · Wymagania: 3.4 Modelowanie problemów z ograniczeniami (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz przeszukiwanie z nawrotami jako przeszukiwanie w głąb po przypisaniach częściowych;
- wybierzesz zmienną heurystyką MRV z rozstrzyganiem remisów przez stopień i uporządkujesz wartości heurystyką LCV;
- prześledzisz ręcznie forward checking i rozpoznasz wyczerpanie dziedziny;
- wyjaśnisz, dlaczego MRV bez forward checking nic nie daje na *n* hetmanach;
- zaimplementujesz te trzy elementy i przeszukiwanie, które z nich korzysta.

## Problem

W lekcji 3.4 dzień `small` miał 840 milionów pełnych przypisań i ich przegląd trwałby około godziny. Dzień `peak` ma ich 2,6 · 10<sup>21</sup>, a sudoku 10<sup>54</sup>. Rozwiązania trzeba więc szukać tak, żeby prawie żadnego z tych przypisań nie oglądać.

## Intuicja

Przeszukiwanie z nawrotami (*backtracking*) przypisuje zmienne po kolei i po każdym przypisaniu sprawdza ograniczenia. Gdy wartość koliduje z czymś, co już przypisano, nie idzie dalej, tylko próbuje następnej wartości. Gdy żadna wartość nie pasuje, cofa się do poprzedniej zmiennej. Jedna kolizja wcześnie w drzewie odcina wszystkie przypisania, które mają ten sam początek.

Dwie decyzje bardzo mocno wpływają na to, ile pracy zostaje: którą zmienną przypisać teraz i w jakiej kolejności próbować jej wartości. Trzecia rzecz to patrzenie w przód: po przypisaniu można od razu usunąć z dziedzin sąsiadów wartości, które już nie pasują, i zauważyć ślepy zaułek, zanim się w niego wejdzie.

## Model formalny i pseudokod

### Przeszukiwanie z nawrotami

To przeszukiwanie w głąb z [lekcji 2.2](../../02_search/02_bfs_dfs/README.pl.md) po drzewie przypisań częściowych z lekcji 3.4: na każdym poziomie przypisujemy jedną zmienną. Algorytm z AIMA (rys. 6.5), w wersji z bieżącymi dziedzinami przekazywanymi jawnie:

```text
function BACKTRACKING-SEARCH(csp) returns rozwiązanie albo porażka
    return BACKTRACK(csp, {}, dziedziny csp)

function BACKTRACK(csp, przypisanie, dziedziny) returns rozwiązanie albo porażka
    if przypisanie jest pełne then return przypisanie
    var ← SELECT-UNASSIGNED-VARIABLE(csp, przypisanie, dziedziny)
    for each wartość in ORDER-DOMAIN-VALUES(csp, var, przypisanie, dziedziny) do
        if wartość jest spójna z przypisaniem then
            dodaj {var = wartość} do przypisania
            nowe ← INFERENCE(csp, var, wartość, przypisanie, dziedziny)
            if nowe ≠ porażka then
                wynik ← BACKTRACK(csp, przypisanie, nowe)
                if wynik ≠ porażka then return wynik
            usuń {var = wartość} z przypisania
    return porażka
```

`INFERENCE` zwraca nowe dziedziny, a stare zostają nietknięte. Po nawrocie wystarczy więc wrócić do starego słownika dziedzin, bez cofania zmian jedna po drugiej.

Przy forward checking test „wartość jest spójna z przypisaniem” zawsze przechodzi, bo FC usunął już z dziedzin wartości sprzeczne z przypisaniem. Zostawiamy go, bo bez FC jest potrzebny. Liczy się też do sprawdzeń w tabeli niżej, więc jeśli go pominiesz, Twoja liczba sprawdzeń będzie mniejsza.

### Wybór zmiennej: MRV

Heurystyka **MRV** (*minimum remaining values*) wybiera zmienną, której zostało najmniej wartości w bieżącej dziedzinie. Nazywa się ją też regułą „najpierw porażka” (*fail first*). Jeśli jakiejś zmiennej i tak nie da się przypisać wartości, lepiej przekonać się o tym od razu, a nie po przypisaniu dziesięciu innych.

Na początku wszystkie dziedziny są zwykle równe, więc MRV potrzebuje rozstrzygania remisów. W kursie obowiązuje taka reguła:

1. wygrywa zmienna z najmniejszą bieżącą dziedziną;
2. przy remisie wygrywa ta, która ma więcej **nieprzypisanych** sąsiadów (heurystyka stopnia). Taka zmienna ogranicza najwięcej przyszłych decyzji;
3. przy dalszym remisie wygrywa ta, która jest wcześniej w `csp.variables`.

### Kolejność wartości: LCV

Heurystyka **LCV** (*least constraining value*) próbuje najpierw wartości, która najmniej ogranicza sąsiadów. Kosztem wartości jest liczba wartości, które usunęłaby z bieżących dziedzin **nieprzypisanych** sąsiadów. Wartości sortujemy rosnąco według kosztu, a przy równym koszcie zachowują kolejność z dziedziny (sortowanie stabilne). To reguła „najpierw sukces” (*fail last*): szukamy jednego rozwiązania, więc warto iść tam, gdzie zostaje najwięcej możliwości.

MRV i LCV działają w przeciwnych kierunkach, ale nie ma w tym sprzeczności. Każdą zmienną i tak trzeba przypisać, więc warto zacząć od najtrudniejszej. Wartość wystarczy jedna, więc warto wybrać tę, która zostawia najwięcej możliwości.

### Forward checking

Po przypisaniu *X* = *x* **forward checking** przegląda nieprzypisanych sąsiadów *X* i usuwa z ich dziedzin wartości, które z *x* kolidują. Jeśli któraś dziedzina zostanie pusta, przypisanie prowadzi w ślepy zaułek i można od razu spróbować następnej wartości. Takie opróżnienie dziedziny to **wyczerpanie dziedziny** (*wipeout*). W kursie funkcja zwraca nowe dziedziny, w których *X* ma już tylko wartość *x*, albo `None` przy wyczerpaniu.

### Dlaczego MRV potrzebuje forward checking

MRV porównuje bieżące dziedziny. Bez forward checking bieżące dziedziny się nie zmieniają, więc wszystkie zmienne mają tyle wartości co na początku. W *n* hetmanach każda kolumna ma *n* wartości i *n* − 1 sąsiadów, więc MRV wybiera zawsze pierwszą nieprzypisaną kolumnę. Przeszukiwanie jest wtedy identyczne ze zwykłym backtrackingiem. Dla 8 hetmanów oba robią 113 przypisań i 2 438 sprawdzeń ograniczeń, a dla 20 hetmanów 199 635 przypisań i ponad 25 milionów sprawdzeń. MRV z forward checking potrzebuje na 20 hetmanach 145 przypisań.

## Prześledź ręcznie

### Przykład rozwiązany

Mapa województw w trzech kolorach: 🟥 czerwony, 🟩 zielony, 🟦 niebieski. Trzy kroki przeszukiwania z MRV, pierwszą wartością z dziedziny i forward checking. Kolumna pokazuje dziedziny po danym kroku, a **= 🟥** oznacza zmienną już przypisaną:

<!-- generated:fc-table example=map_3 steps=3 lang=pl -->
| Województwo | Na starcie | WP = 🟥 | LD = 🟩 | KP = 🟦 |
|---|---|---|---|---|
| dolnośląskie (DS) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |
| kujawsko-pomorskie (KP) | 🟥🟩🟦 | 🟩🟦 | 🟦 | **= 🟦** |
| lubelskie (LU) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| lubuskie (LB) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |
| łódzkie (LD) | 🟥🟩🟦 | 🟩🟦 | **= 🟩** | **= 🟩** |
| małopolskie (MA) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| mazowieckie (MZ) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥 |
| opolskie (OP) | 🟥🟩🟦 | 🟩🟦 | 🟦 | 🟦 |
| podkarpackie (PK) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| podlaskie (PD) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 |
| pomorskie (PM) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩 |
| śląskie (SL) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥🟦 |
| świętokrzyskie (SK) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟦 | 🟥🟦 |
| warmińsko-mazurskie (WN) | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩🟦 | 🟥🟩 |
| wielkopolskie (WP) | 🟥🟩🟦 | **= 🟥** | **= 🟥** | **= 🟥** |
| zachodniopomorskie (ZP) | 🟥🟩🟦 | 🟩🟦 | 🟩🟦 | 🟩🟦 |

Wybory MRV: WP (3 wartości, 7 nieprzypisanych sąsiadów) → LD (2 wartości, 5 nieprzypisanych sąsiadów) → KP (1 wartość, 3 nieprzypisanych sąsiadów).
<!-- /generated -->

- **Krok 1.** Na starcie wszystkie dziedziny mają 3 wartości, więc remis rozstrzyga stopień. Wielkopolskie ma 7 sąsiadów, najwięcej ze wszystkich, i dostaje kolor czerwony. Forward checking usuwa czerwony z dziedzin jego sąsiadów.
- **Krok 2.** Najmniejsze dziedziny, po 2 wartości, mają teraz sąsiedzi WP. Spośród nich łódzkie ma najwięcej nieprzypisanych sąsiadów: KP, MZ, OP, SL i SK, czyli 5. Kujawsko-pomorskie ma ich 4. LD dostaje zielony.
- **Krok 3.** Kujawsko-pomorskie i opolskie mają po jednej wartości. KP ma 3 nieprzypisanych sąsiadów (MZ, PM, WN), a OP tylko 2 (DS, SL), więc wygrywa KP i dostaje niebieski.

Po trzecim kroku MZ ma już tylko czerwony, PM tylko zielony, a WN czerwony albo zielony. WN graniczy z MZ i z PM, więc żaden kolor dla niego nie zostanie. Forward checking tego nie widzi, bo sprawdza wyłącznie sąsiadów zmiennej, którą właśnie przypisano. Konflikt wyjdzie dopiero wtedy, gdy przypiszemy MZ albo PM. Lekcja 3.6 pokaże metodę, która widzi go od razu.

### Twoja kolej

Weź mapę w trzech kolorach. Mazowieckie ma już kolor czerwony, a świętokrzyskie zielony. Po każdym z tych przypisań zrobiono forward checking. Tabela sąsiadów:

<!-- generated:neighbour-table example=map_3 lang=pl -->
| Województwo | Sąsiedzi |
|---|---|
| dolnośląskie (DS) | lubuskie (LB), opolskie (OP), wielkopolskie (WP) |
| kujawsko-pomorskie (KP) | łódzkie (LD), mazowieckie (MZ), pomorskie (PM), warmińsko-mazurskie (WN), wielkopolskie (WP) |
| lubelskie (LU) | mazowieckie (MZ), podkarpackie (PK), podlaskie (PD), świętokrzyskie (SK) |
| lubuskie (LB) | dolnośląskie (DS), wielkopolskie (WP), zachodniopomorskie (ZP) |
| łódzkie (LD) | kujawsko-pomorskie (KP), mazowieckie (MZ), opolskie (OP), śląskie (SL), świętokrzyskie (SK), wielkopolskie (WP) |
| małopolskie (MA) | podkarpackie (PK), śląskie (SL), świętokrzyskie (SK) |
| mazowieckie (MZ) | kujawsko-pomorskie (KP), lubelskie (LU), łódzkie (LD), podlaskie (PD), świętokrzyskie (SK), warmińsko-mazurskie (WN) |
| opolskie (OP) | dolnośląskie (DS), łódzkie (LD), śląskie (SL), wielkopolskie (WP) |
| podkarpackie (PK) | lubelskie (LU), małopolskie (MA), świętokrzyskie (SK) |
| podlaskie (PD) | lubelskie (LU), mazowieckie (MZ), warmińsko-mazurskie (WN) |
| pomorskie (PM) | kujawsko-pomorskie (KP), warmińsko-mazurskie (WN), wielkopolskie (WP), zachodniopomorskie (ZP) |
| śląskie (SL) | łódzkie (LD), małopolskie (MA), opolskie (OP), świętokrzyskie (SK) |
| świętokrzyskie (SK) | lubelskie (LU), łódzkie (LD), małopolskie (MA), mazowieckie (MZ), podkarpackie (PK), śląskie (SL) |
| warmińsko-mazurskie (WN) | kujawsko-pomorskie (KP), mazowieckie (MZ), podlaskie (PD), pomorskie (PM) |
| wielkopolskie (WP) | dolnośląskie (DS), kujawsko-pomorskie (KP), lubuskie (LB), łódzkie (LD), opolskie (OP), pomorskie (PM), zachodniopomorskie (ZP) |
| zachodniopomorskie (ZP) | lubuskie (LB), pomorskie (PM), wielkopolskie (WP) |
<!-- /generated -->

1. Którą zmienną wybierze teraz MRV z regułą remisów z tej lekcji? Wpisz jej kod w `MRV_CHOICE`.
2. Ta zmienna dostaje kolor niebieski i znowu działa forward checking. Wpisz w `DOMAINS_AFTER_FC` dziedziny jej **nieprzypisanych** sąsiadów jako zbiory kolorów, na przykład `{"DS": {"red", "green"}}`. Kolory zapisuj po angielsku: `"red"`, `"green"`, `"blue"`.

## Własności

| | Backtracking z MRV, LCV i forward checking |
|---|---|
| Zupełność | tak: przy skończonych dziedzinach znajduje rozwiązanie, jeśli istnieje, i stwierdza jego brak |
| Czas | w najgorszym razie O(*d*<sup>*n*</sup>), jak każde przeszukiwanie przypisań; w praktyce o rzędy wielkości mniej |
| Pamięć | O(*n*<sup>2</sup>·*d*): każdy z *n* poziomów trzyma własną kopię dziedzin |

Przypisania i sprawdzenia ograniczeń w wersji wzorcowej. „> 300 tys.” oznacza, że przeszukiwanie przerwano po 300 000 sprawdzeń. Dwie komórki kolumny FC, dla 20 hetmanów i sudoku `medium`, zmierzono bez limitu, żeby pokazać, ile naprawdę kosztują:

| Problem | zwykły | MRV | FC | MRV + FC | MRV + FC + LCV |
|---|---|---|---|---|---|
| mapa, 3 kolory (brak rozwiązania) | 3 165 / 17 751 | 702 / 3 633 | 363 / 2 292 | 45 / 429 | 45 / 792 |
| 8 hetmanów | 113 / 2 438 | 113 / 2 438 | 88 / 1 128 | 75 / 1 053 | 39 / 1 617 |
| 20 hetmanów | > 300 tys. | > 300 tys. | 145 151 / 4 187 648 | 145 / 5 973 | 31 / 31 157 |
| sudoku `medium` | > 300 tys. | > 300 tys. | 32 475 / 1 019 360 | 106 / 4 925 | 98 / 8 397 |
| sudoku `hard` | > 300 tys. | > 300 tys. | > 300 tys. | 1 383 / 52 047 | 3 039 / 198 160 |
| dzień `peak` | > 300 tys. | > 300 tys. | > 300 tys. | 16 / 2 397 | 2 076 / 119 112 |

Wnioski z tabeli:

- **MRV bez FC nie pomaga na hetmanach,** z powodu opisanego wyżej. Na mapie pomaga, bo remisy rozstrzyga stopień, a ten zmienia się z każdym przypisaniem.
- **MRV z FC to największy zysk:** na 20 hetmanach z ponad 25 milionów sprawdzeń robi się 6 tysięcy.
- **LCV nie zawsze się opłaca.** Na 8 i 20 hetmanach zmniejsza liczbę przypisań, ale każdą wartość trzeba ocenić, co kosztuje sprawdzenia. Na trudnym sudoku i w dniu `peak` prowadzi przeszukiwanie gorszą drogą i przypisań jest więcej.

## Ograniczenia

- **Forward checking widzi tylko bezpośrednich sąsiadów.** Konflikt między dwiema nieprzypisanymi zmiennymi, jak WN z przykładu, wychodzi dopiero po kolejnym przypisaniu. Lekcja 3.6 o spójności łuków rozwiązuje ten problem.
- **Nawroty są chronologiczne.** Po porażce przeszukiwanie wraca do ostatnio przypisanej zmiennej, nawet jeśli nie miała nic wspólnego z konfliktem. W przykładzie dziedzinę WN opróżniają przypisania KP, MZ i PM. Jeśli ostatnio przypisaną zmienną była taka, która z WN nie ma nic wspólnego, na przykład opolskie, zwykły backtracking wróci najpierw do niej i przejrzy jej pozostałe wartości, choć żadna nie pomoże. **Skok wstecz** (*backjumping*) zapamiętuje, które przypisania spowodowały konflikt, i wraca od razu do najpóźniejszego z nich. W tym kursie go nie implementujemy.

## Częste błędy

1. **MRV bez rozstrzygania remisów.** Przy równych dziedzinach wybierana jest po prostu pierwsza zmienna. Na początku przeszukiwania, gdy wszystkie dziedziny są równe, MRV wybiera wtedy na ślepo.
2. **Stopień liczony z przypisanymi sąsiadami.** Funkcja rozstrzyga remis liczbą wszystkich sąsiadów zamiast tylko nieprzypisanych. Zmienna, której sąsiedzi są już przypisani, nie ogranicza żadnych przyszłych decyzji.
3. **Odwrócone LCV.** Wartości są sortowane od najbardziej ograniczającej, np. przez `reverse=True` albo odwrócony znak klucza. To reguła odwrotna do tej, której chcemy.
4. **Pusta dziedzina przekazana dalej.** Forward checking usuwa wartości, ale nie sprawdza, czy któraś dziedzina została pusta. Przeszukiwanie schodzi wtedy o poziom głębiej i dopiero tam zauważa, że zmienna nie ma żadnej wartości. Funkcja łamie przy tym umowę, która każe przy wyczerpaniu zwrócić `None`.
5. **Dziedziny przycinane w miejscu.** Forward checking zmienia słownik, który dostał, zamiast kopii. Po nawrocie przeszukiwanie widzi dziedziny przycięte przez gałąź, której już nie ma.
6. **Wynik forward checking wyrzucony.** Przeszukiwanie sprawdza, czy forward checking zwrócił `None`, ale dalej idzie ze starymi dziedzinami. MRV widzi wtedy pełne dziedziny i przeszukiwanie robi miliony sprawdzeń.
7. **Przypisanie, którego nikt nie cofa.** Po ślepym zaułku zmienna zostaje w przypisaniu. Przeszukiwanie uważa ją dalej za przypisaną i omija rozwiązania.
8. **LCV liczone na pełnych dziedzinach.** Koszt wartości jest liczony na `csp.domains`, a nie na bieżących dziedzinach, albo LCV sortuje wartości z `csp.domains[var]`. Wartości, które forward checking już usunął, wracają do gry, a ocena przestaje mówić, ile dana wartość naprawdę odbiera sąsiadom.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: MRV i forward checking ręcznie

Wypełnij w `task.py` stałe `MRV_CHOICE` i `DOMAINS_AFTER_FC` dla mapy z sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje:

- `select_unassigned_variable(csp, assignment, domains)` zwraca zmienną wybraną przez MRV z regułą remisów z tej lekcji;
- `order_domain_values(csp, var, assignment, domains)` zwraca listę wartości `domains[var]` w kolejności LCV;
- `forward_check(csp, var, value, assignment, domains)` zwraca nowe dziedziny albo `None` przy wyczerpaniu. Nie zmienia słownika `domains`;
- `backtracking_search(csp)` zwraca rozwiązanie (słownik) albo `None` i korzysta z trzech funkcji powyżej.

`domains` to bieżące dziedziny: słownik, który każdej zmiennej przypisuje krotkę jej wartości. Na początku jest kopią `dict(csp.domains)`. `csp.domains` jest tylko do odczytu. `task.py` nie importuje `introai.csp.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/03_games_and_csp/05_backtracking
```

Każda funkcja pomocnicza ma własne testy na małych problemach. Przeszukiwanie musi rozwiązać mapę, 8 hetmanów, sudoku i dzień `small`, stwierdzić brak rozwiązania mapy w trzech kolorach i dnia `overbooked` oraz zmieścić się w 300 000 sprawdzeń ograniczeń na 20 hetmanach i sudoku `medium`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Dokładnej liczby sprawdzeń.** Test wydajności ma duży zapas: wersja wzorcowa robi 31 157 i 8 397 sprawdzeń przy limicie 300 000. Przeszukiwanie z drobną nieefektywnością przejdzie.
- **Kolejności rozwiązań.** Gdy problem ma wiele rozwiązań, testy przyjmują każde poprawne.
- **Pamięci.** Kopiowanie dziedzin na każdym poziomie nie jest mierzone.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, kiedy LCV się nie opłaca.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Tabela heurystyk policzona na żywo z Twoimi funkcjami: ile przypisań i sprawdzeń kosztuje każda kombinacja na mapie, hetmanach, sudoku i dniach dostaw?
2. *n* hetmanów dla *n* od 4 do 40: jak rośnie liczba przypisań przy FC, MRV + FC i MRV + FC + LCV?
3. Mapa w czterech i w trzech kolorach: jak wygląda kolorowanie i ile przypisań potrzeba, żeby udowodnić, że trzy kolory nie wystarczą?

## Pytania kontrolne

1. Dlaczego MRV bez forward checking nic nie zmienia na *n* hetmanach?
2. MRV wybiera zmienną „najpierw porażka”, a LCV wartość „najpierw sukces”. Dlaczego to nie jest sprzeczność?
3. Na trudnym sudoku LCV podwaja liczbę przypisań. Jak to możliwe, skoro wybiera wartości, które zostawiają najwięcej możliwości?
4. Dlaczego mapy Polski nie da się pokolorować trzema kolorami? Wskaż fragment mapy, który to przesądza.
5. Opisz własnymi słowami, czym skok wstecz różni się od zwykłego nawrotu.

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: MRV</summary>

Przejdź po `csp.variables`, pomijając przypisane. Dla każdej zmiennej policz klucz: `(len(domains[var]), -liczba_nieprzypisanych_sąsiadów)`. Wybierz zmienną z najmniejszym kluczem: `min` zwraca pierwszy z równych, więc przy pełnym remisie wygra zmienna wcześniejsza w `csp.variables`.

</details>

<details>
<summary>Podpowiedź 2: forward checking</summary>

Zacznij od `new = dict(domains)`. Dla każdego nieprzypisanego sąsiada `other` zbuduj krotkę wartości `y` z `domains[other]`, dla których `csp.satisfies(var, value, other, y)` jest prawdą. Jeśli jest pusta, zwróć `None`, a w przeciwnym razie zapisz ją w `new[other]`.

</details>

<details>
<summary>Podpowiedź 3: przeszukiwanie</summary>

Napisz funkcję wewnętrzną `backtrack(assignment, domains)` dokładnie według pseudokodu. Po nieudanej próbie usuń zmienną z przypisania (`del assignment[var]`), a następną wartość próbuj ze starymi `domains`, nie z tymi, które zwrócił forward checking.

</details>

## Co zapamiętać

- Backtracking to przeszukiwanie w głąb po przypisaniach częściowych, które cofa się przy pierwszym konflikcie.
- MRV wybiera najtrudniejszą zmienną (najpierw porażka), a remisy rozstrzyga stopień. LCV wybiera najłatwiejszą wartość (najpierw sukces).
- Forward checking przycina dziedziny sąsiadów po każdym przypisaniu i wcześnie wykrywa wyczerpanie. Bez niego MRV nie ma czego porównywać.
- Forward checking nie widzi konfliktów między zmiennymi nieprzypisanymi, a zwykły backtracking cofa się chronologicznie, nawet do zmiennych, które z konfliktem nie mają nic wspólnego.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/03_games_and_csp/05_backtracking/](../../../solutions/03_games_and_csp/05_backtracking/).
- Lekcja opcjonalna [3.6](../06_ac3/README.pl.md) pokazuje propagację ograniczeń AC-3, która widzi konflikty dalej niż forward checking.
- Lekcja opcjonalna 4.5 rozwiązuje ten sam dzień dostaw zupełnie inaczej: algorytmem genetycznym.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 6.3 (przeszukiwanie z nawrotami, MRV, LCV, forward checking, skok wstecz).
- R. M. Haralick, G. L. Elliott, *Increasing tree search efficiency for constraint satisfaction problems*, Artificial Intelligence 14(3), 1980, s. 263–313.
