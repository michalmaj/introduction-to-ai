[English](answers.md) | **Polski**

# Lekcja 5.5 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/05_knowledge_and_logic/05_first_order_logic/README.pl.md).

## Część A

### Ćwiczenie 1: zapis zdań

```python
SENTENCES = {1: "b", 2: "c", 3: "a", 4: "b"}
```

1. „Każdy produkt chłodzony stoi w chłodni” to ∀ z ⇒ (b). Zapis a) twierdzi, że każdy obiekt jest chłodzonym produktem w chłodni. Zapis c) jest prawdziwy, gdy istnieje choć jeden obiekt, który nie jest chłodzony.
2. „Któryś robot się ładuje” to ∃ z ∧ (c). Zapis a) jest prawdziwy, gdy istnieje cokolwiek, co nie jest robotem. Zapis b) twierdzi, że każdy obiekt jest ładującym się robotem.
3. „Każdy regał stoi w jakiejś strefie” to ∀*s* … ∃*z* (a). W zapisie b) jedna strefa mieści wszystkie regały, a w c) każdy regał stoi w każdej strefie.
4. „Żaden produkt łatwopalny nie stoi przy ładowarkach” to b): dla każdego produktu, jeśli jest łatwopalny, to nie ma strefy przy ładowarkach, w której jest przechowywany. Zapis a) mówi tylko o jednym produkcie, a c) o produktach, które **nie** są łatwopalne.

### Ćwiczenie 2: najogólniejsze unifikatory

```python
MGU = [
    {"x": "Milk", "z": "ColdRoom"},
    {"x": "Robot1", "y": "Zone(Robot1)"},
    "failure",
    "failure",
    {"x": "AisleA", "y": "AisleA", "z": "AisleA"},
    {"x": "z", "y": "z"},
]
```

<!-- generated:unify-trace example=mgu_exercise lang=pl -->
**1. Stored(x, ColdRoom) i Stored(Milk, z)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Stored(x, ColdRoom) i Stored(Milk, z) | ten sam symbol Stored i tyle samo argumentów: porównujemy je po kolei | {} |
| x i Milk | nowe wiązanie x/Milk | {x/Milk} |
| ColdRoom i z | nowe wiązanie z/ColdRoom | {x/Milk, z/ColdRoom} |

Najogólniejszy unifikator: {x/Milk, z/ColdRoom}. Oba wyrażenia przechodzą w Stored(Milk, ColdRoom).

**2. Near(x, Zone(x)) i Near(Robot1, y)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Near(x, Zone(x)) i Near(Robot1, y) | ten sam symbol Near i tyle samo argumentów: porównujemy je po kolei | {} |
| x i Robot1 | nowe wiązanie x/Robot1 | {x/Robot1} |
| Zone(x) i y | nowe wiązanie y/Zone(x) | {x/Robot1, y/Zone(x)} |

Najogólniejszy unifikator: {x/Robot1, y/Zone(Robot1)}. Oba wyrażenia przechodzą w Near(Robot1, Zone(Robot1)).

**3. Near(x, Zone(x)) i Near(y, y)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Near(x, Zone(x)) i Near(y, y) | ten sam symbol Near i tyle samo argumentów: porównujemy je po kolei | {} |
| x i y | nowe wiązanie x/y | {x/y} |
| Zone(x) i y | y występuje w Zone(x), czyli w Zone(y): porażka (sprawdzenie wystąpień) | — |

Brak unifikatora.

**4. Route(x, x) i Route(Dock, AisleA)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Route(x, x) i Route(Dock, AisleA) | ten sam symbol Route i tyle samo argumentów: porównujemy je po kolei | {} |
| x i Dock | nowe wiązanie x/Dock | {x/Dock} |
| x i AisleA | x ma już wartość Dock, więc porównujemy Dock i AisleA | {x/Dock} |
| Dock i AisleA | różne symbole Dock i AisleA: porażka | — |

Brak unifikatora.

**5. Path(x, y, x) i Path(y, z, AisleA)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Path(x, y, x) i Path(y, z, AisleA) | ten sam symbol Path i tyle samo argumentów: porównujemy je po kolei | {} |
| x i y | nowe wiązanie x/y | {x/y} |
| y i z | nowe wiązanie y/z | {x/y, y/z} |
| x i AisleA | x ma już wartość y, więc porównujemy y i AisleA | {x/y, y/z} |
| y i AisleA | y ma już wartość z, więc porównujemy z i AisleA | {x/y, y/z} |
| z i AisleA | nowe wiązanie z/AisleA | {x/y, y/z, z/AisleA} |

Najogólniejszy unifikator: {x/AisleA, y/AisleA, z/AisleA}. Oba wyrażenia przechodzą w Path(AisleA, AisleA, AisleA).

**6. Stored(x, y) i Stored(z, z)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Stored(x, y) i Stored(z, z) | ten sam symbol Stored i tyle samo argumentów: porównujemy je po kolei | {} |
| x i z | nowe wiązanie x/z | {x/z} |
| y i z | nowe wiązanie y/z | {x/z, y/z} |

Najogólniejszy unifikator: {x/z, y/z}. Oba wyrażenia przechodzą w Stored(z, z).
<!-- /generated -->

- W parze 3 *x* zostaje związane z *y*, a potem *y* miałoby być *Zone*(*x*), czyli *Zone*(*y*). Sprawdzanie wystąpień to wykrywa.
- W parze 5 łańcuch *x*/*y*, *y*/*z*, *z*/AisleA jest równie dobry jak trzy wiązania z AisleA: testy przyjmą oba.
- W parze 6 równie dobre są {*z*/*x*, *y*/*x*} albo {*x*/*y*, *z*/*y*}. Odpowiedź {*x*/Milk, *y*/Milk, *z*/Milk} unifikuje parę, ale nie jest najogólniejsza.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji: `occurs` jest rekurencyjne, a `unify` korzysta z pomocniczej `unify_var` i zwraca `{**theta, var: x}`, więc nigdy nie zmienia podanego `theta`.

Alternatywy:

- [unify_with_a_stack.py](alternatives/unify_with_a_stack.py) trzyma pary do zunifikowania na stosie zamiast rekurencji, a zmienne związane w `theta` sprawdza przez ich wartość;
- [unify_idempotent.py](alternatives/unify_idempotent.py) przy każdym nowym wiązaniu podstawia je w pozostałych wartościach, więc w `theta` nie ma łańcuchów.

## Pytania kontrolne

### 1. ∀ z ⇒, ∃ z ∧

∀*r* (*Robot*(*r*) ⇒ *HasBattery*(*r*)) ogranicza twierdzenie do robotów: dla obiektu, który nie jest robotem, implikacja jest prawdziwa i nic o nim nie mówi. Z ∧ zdanie mówiłoby, że każdy obiekt jest robotem z baterią, co w magazynie z mlekiem i regałami jest fałszem. ∃*s* (*Shelf*(*s*) ∧ *Empty*(*s*)) wymaga obiektu, który jest regałem i jest pusty. Z ⇒ wystarczyłby dowolny obiekt, który nie jest regałem, bo implikacja z fałszywą przesłanką jest prawdziwa, więc zdanie byłoby prawdziwe prawie zawsze.

Dobra odpowiedź zawiera:

- znaczenie obu zdań z odwrotnym spójnikiem;
- rolę fałszywej przesłanki implikacji.

### 2. Propozycjonalizacja a unifikacja

Reguła ma trzy zmienne, więc 31<sup>3</sup> = 29 791 wersji bez zmiennych, prawie wszystkie bezużyteczne. Unifikacja podstawia tylko wartości, które pasują do istniejących faktów: przesłanka *Reachable*(*a*, *b*) wiąże *a* i *b* z argumentami znanego faktu, a *Door*(*b*, *c*) dopasowuje się tylko do drzwi, które zaczynają się w tym samym *b*. W eksperymencie 2 całe wnioskowanie w magazynie wywołało `unify` 18 175 razy, a propozycjonalizacja dałaby 64 387 reguł do sprawdzania w każdej rundzie.

Dobra odpowiedź zawiera:

- liczbę 29 791 z wyjaśnieniem;
- wyjaśnienie, że unifikacja kieruje się faktami.

### 3. Sprawdzanie wystąpień

P(*x*, *F*(*x*)) i P(*y*, *y*): najpierw *x*/*y*, potem *F*(*x*) z *y*. Bez sprawdzania wystąpień powstaje *y*/*F*(*x*), czyli *y* = *F*(*y*). Żaden skończony term tego nie spełnia, a podstawianie wartości zmiennej nigdy się nie kończy: *F*(*F*(*F*(…))). Program, który użyje takiego wyniku, zapętli się albo wyprowadzi wniosek, który z bazy nie wynika. Ze sprawdzaniem wystąpień UNIFY poprawnie odpowiada „brak”.

Dobra odpowiedź zawiera wynik bez sprawdzania wystąpień i jego skutek: nieskończony term albo niepoprawne wnioskowanie.

### 4. Przemianowanie zmiennych

Zmienne każdej reguły są związane jej własnym kwantyfikatorem, więc *x* w jednym zdaniu i *x* w drugim to różne zmienne. Bez przemianowania unifikacja traktuje je jak jedną i wymusza na nich tę samą wartość. Przykład: w bazie jest „każdy zna Elizabeth”, Knows(*x*, Elizabeth), a pytamy „kogo zna John?”, Knows(John, *x*). Bez przemianowania para nie ma unifikatora i gubimy odpowiedź Elizabeth. Po przemianowaniu na Knows(*z*17, Elizabeth) unifikator {*z*17/John, *x*/Elizabeth} daje Knows(John, Elizabeth). To samo dzieje się, gdy w jednym dowodzie dwa razy używamy tej samej reguły.

Dobra odpowiedź zawiera:

- informację, że zmienne różnych zdań są niezależne;
- przykład zgubionego wniosku.

### 5. Kiedy wnioskowanie się kończy

W bazie magazynu reguły nie mają symboli funkcyjnych, więc nowe fakty składają się wyłącznie ze stałych bazy. Faktów z 31 stałymi i skończoną liczbą predykatów jest skończenie wiele, a każda runda dodaje przynajmniej jeden nowy, więc rundy muszą się skończyć. Reguła *Nat*(*x*) ⇒ *Nat*(*S*(*x*)) tworzy nowe termy, *S*(Zero), *S*(*S*(Zero)), …, więc faktów jest nieskończenie wiele i każda runda przynosi nowy. Wynikanie w logice pierwszego rzędu jest półrozstrzygalne: wnioskowanie znajdzie każdy wniosek, który wynika, ale nie zawsze może stwierdzić, że wniosek nie wynika.

Dobra odpowiedź zawiera:

- skończoną liczbę faktów bez symboli funkcyjnych;
- nieskończenie wiele termów z symbolem funkcyjnym;
- pojęcie półrozstrzygalności albo jego opis.

## Pomiary z notebooka

Wersja wzorcowa:

| Pomiar | Wynik |
|---|---|
| Eksperyment 1 | trzy pierwsze pary Knows się unifikują, czwarta dopiero po przemianowaniu; trzy pary bez unifikatora przez sprawdzanie wystąpień |
| Eksperyment 2: magazyn | 40 faktów, 50 nowych w 4 rundach (18, 14, 13, 5); `unify` wywołane 18 175 razy |
| Eksperyment 2: wnioski | w złym miejscu Cheese i Paint; nie da się zabrać Boxes (antresola nie ma drzwi) |
| Eksperyment 3: magazyn | 31 stałych; 64 387 reguł bez zmiennych zamiast 7 (dwie reguły po 29 791, pięć po 961) |
| Eksperyment 3: hala 20 × 12 | 57 600 reguł bez zmiennych, z czego 896 o sąsiednich polach; z trzech suchych pól 6 bezpiecznych |
| Eksperyment 4: *Nat* | bez limitu pakiet odmawia; z limitem 5 rund każda runda daje jeden nowy fakt |
| Eksperyment 5 (przykład z notebooka) | 51 nowych faktów w 4 rundach; w złym miejscu Boxes, Cheese i Paint |
