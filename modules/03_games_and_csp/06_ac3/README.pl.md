[English](README.md) | **Polski**

# Lekcja 3.6 — Propagacja ograniczeń AC-3

**Opcjonalna** · Wymagania: 3.5 Backtracking z heurystykami i forward checking (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- sprawdzisz, czy łuk jest spójny, i zawęzisz dziedzinę procedurą `revise`;
- prześledzisz ręcznie algorytm AC-3 i powiesz, które łuki wracają do kolejki;
- wyjaśnisz, dlaczego wynik AC-3 nie zależy od kolejności łuków;
- porównasz MAC z forward checking: co zyskujemy, a co tracimy;
- pokażesz problem, który jest spójny łukowo, a mimo to nie ma rozwiązania.

## Problem

W lekcji 3.5 po trzech krokach na mapie w trzech kolorach mazowieckie miało już tylko czerwony, pomorskie tylko zielony, a warmińsko-mazurskie, które graniczy z obydwoma, czerwony albo zielony. Dla WN nie mogło zostać nic, ale forward checking tego nie zauważył, bo patrzy wyłącznie na sąsiadów zmiennej, którą właśnie przypisano. Przeszukiwanie szło dalej w ślepy zaułek.

Potrzebna jest metoda, która przenosi skutki zawężenia dalej: skoro MZ może być tylko czerwone, to WN nie może być czerwone, a skoro PM może być tylko zielone, to WN nie może być zielone.

## Intuicja

Forward checking usuwa wartości z dziedzin sąsiadów przypisanej zmiennej i na tym się zatrzymuje. Propagacja ograniczeń idzie dalej: każde zawężenie dziedziny może zawęzić dziedziny sąsiadów, to z kolei ich sąsiadów i tak dalej, aż nic już się nie zmienia. Czasem w ten sposób jakaś dziedzina zostaje pusta, a wtedy wiadomo, że rozwiązania nie ma. Czasem każda dziedzina zostaje z jedną wartością, a wtedy rozwiązanie jest gotowe bez żadnego przeszukiwania.

## Model formalny i pseudokod

### Spójność łuków

**Łuk** to uporządkowana para sąsiadów (*X*, *Y*). Każde ograniczenie binarne między *X* i *Y* daje dwa łuki: (*X*, *Y*) i (*Y*, *X*). Łuk (*X*, *Y*) jest **spójny**, gdy każda wartość z dziedziny *X* ma w dziedzinie *Y* co najmniej jedną wartość, która z nią pasuje. Taką wartość nazywamy **wsparciem**. Problem jest **spójny łukowo**, gdy wszystkie jego łuki są spójne.

Procedura `revise(X, Y)` usuwa z dziedziny *X* wartości, które nie mają wsparcia w *Y*. Po niej łuk (*X*, *Y*) jest spójny.

### AC-3

Algorytm AC-3 (AIMA, rys. 6.3) trzyma kolejkę łuków do sprawdzenia:

```text
function AC-3(csp, dziedziny, kolejka) returns dziedziny albo porażka
    while kolejka nie jest pusta do
        (X, Y) ← zdejmij pierwszy łuk z kolejki
        if REVISE(csp, dziedziny, X, Y) then
            if dziedzina X jest pusta then return porażka
            for each Z in sąsiedzi(X) − {Y} do
                dodaj (Z, X) do kolejki, jeśli jeszcze go tam nie ma
    return dziedziny

function REVISE(csp, dziedziny, X, Y) returns true albo false
    zmieniono ← false
    for each x in dziedzina X do
        if żadna y z dziedziny Y nie pasuje do x then
            usuń x z dziedziny X
            zmieniono ← true
    return zmieniono
```

Na początku kolejka zawiera wszystkie łuki, w obu kierunkach. Najważniejszy jest moment, gdy dziedzina *X* się zmieni. Wartości sąsiadów *Z* mogły mieć wsparcie w jednej z usuniętych wartości *X*, więc łuki (*Z*, *X*) trzeba sprawdzić jeszcze raz. Łuku (*Y*, *X*) nie trzeba, bo usunięte wartości *X* i tak nie miały wsparcia w *Y*, więc nie mogły wspierać żadnej wartości *Y*.

### Koszt

Niech *c* oznacza liczbę ograniczeń binarnych, a *d* największą dziedzinę. Łuków jest 2*c*. Łuk (*Z*, *X*) wraca do kolejki tylko wtedy, gdy dziedzina *X* się zmniejszy, a może się zmniejszyć najwyżej *d* razy. Każdy łuk jest więc sprawdzany najwyżej *O*(*d*) razy, a jedno wywołanie `revise` porównuje każdą parę wartości, czyli kosztuje *O*(*d*<sup>2</sup>). Razem AC-3 kosztuje *O*(*c*·*d*<sup>3</sup>).

### Wynik nie zależy od kolejności

Wartość usunięta przez `revise` nie ma wsparcia w bieżącej dziedzinie sąsiada, a dziedziny tylko się zmniejszają, więc później też by go nie miała. Każda kolejność łuków usuwa więc tylko takie wartości, które i tak musiałyby zniknąć. AC-3 kończy się, gdy żaden łuk nie może już nic usunąć. Wynik to największe dziedziny, w których wszystkie łuki są spójne, i jest jeden. Kolejność wpływa tylko na liczbę sprawdzeń.

## Prześledź ręcznie

### Przykład rozwiązany

Zmienne *X*, *Y*, *Z* mają dziedziny {1, 2, 3}, a ograniczenia to *X* < *Y* i *Y* < *Z*. Kolejka zaczyna się od łuków (*X*, *Y*), (*Y*, *X*), (*Y*, *Z*), (*Z*, *Y*). W tabeli „X” w nagłówku oznacza pierwszą zmienną łuku:

<!-- generated:ac3-table example=ac3_worked lang=pl -->
| Krok | Łuk | Usunięte z X | Dziedzina X | Dopisane do kolejki |
|---|---|---|---|---|
| 1 | (X, Y) | 3 | {1, 2} | — |
| 2 | (Y, X) | 1 | {2, 3} | — |
| 3 | (Y, Z) | 3 | {2} | (X, Y) |
| 4 | (Z, Y) | 1, 2 | {3} | — |
| 5 | (X, Y) | 2 | {1} | — |

Kolejka jest pusta. Wynik: X {1}, Y {2}, Z {3}.
<!-- /generated -->

- **Krok 1.** *X* = 3 nie ma większego *Y*, więc znika. *X* nie ma innych sąsiadów niż *Y*, więc nic nie wraca do kolejki.
- **Krok 2.** *Y* = 1 nie ma mniejszego *X*. Łuk (*Z*, *Y*) już czeka w kolejce, więc nie dopisujemy go drugi raz.
- **Krok 3.** *Y* = 3 nie ma większego *Z*. Dziedzina *Y* się zmieniła, więc łuk (*X*, *Y*) wraca do kolejki: wartości *X* mogły stracić wsparcie.
- **Kroki 4–5.** *Z* traci 1 i 2, a *X* traci 2, bo *Y* ma już tylko 2.

*X* był zawężany dwa razy. Wersja, która nie dopisuje łuków z powrotem, skończyłaby z *X* ∈ {1, 2}.

### Twoja kolej

Zmienne *A*, *B*, *C*, *D* mają dziedziny {1, 2, 3, 4}. Graf ograniczeń:

<!-- generated:constraint-graph example=ac3_exercise -->
```mermaid
graph LR
    A((A)) ---|"A #lt; B"| B((B))
    B ---|"B #lt; C"| C((C))
    C ---|"C ≠ D"| D((D))
    A ---|"A + D = 5"| D
```
<!-- /generated -->

Prześledź AC-3. Zacznij od wszystkich łuków w obu kierunkach, w kolejności zmiennych *A*, *B*, *C*, *D* i ich sąsiadów. Wynik nie zależy od kolejności, więc możesz też iść po swojemu. Wpisz dziedziny po zakończeniu AC-3 w `AC3_DOMAINS` jako zbiory, na przykład `{"A": {1, 2}, ...}`.

## Utrzymywanie spójności łuków (MAC)

AC-3 można uruchomić raz, przed przeszukiwaniem, ale można też po każdym przypisaniu, w miejscu forward checking. To **MAC** (*maintaining arc consistency*): po przypisaniu *X* = *x* dziedzina *X* to już tylko {*x*}, a kolejka zaczyna się od łuków (*Z*, *X*) dla każdego nieprzypisanego sąsiada *Z*. Na początku MAC robi to samo co forward checking. Różnica pojawia się, gdy któryś sąsiad straci wartości: forward checking na tym kończy, a AC-3 sprawdza dalej sąsiadów tego sąsiada.

W przykładzie z lekcji 3.5 MAC po przypisaniu KP = 🟦 usuwa czerwony z WN, bo MZ może być już tylko czerwone, a potem zielony, bo PM może być już tylko zielone. Dziedzina WN zostaje pusta, więc przeszukiwanie cofa się od razu.

MAC kosztuje więcej sprawdzeń na jedno przypisanie, ale zwykle potrzebuje mniej przypisań. Przypisania i sprawdzenia w wersji wzorcowej, obie z MRV:

| Problem | MRV + FC | MRV + MAC |
|---|---|---|
| mapa, 3 kolory (brak rozwiązania) | 45 / 429 | 9 / 597 |
| 20 hetmanów | 145 / 5 973 | 52 / 39 766 |
| sudoku `hard` | 1 383 / 52 047 | 633 / 209 045 |
| dzień `peak` | 16 / 2 397 | 16 / 26 560 |
| dzień `overbooked` (brak rozwiązania) | 42 / 3 109 | 12 / 7 607 |

## Własności i ograniczenia

| | AC-3 |
|---|---|
| Wynik | największe dziedziny, w których wszystkie łuki są spójne; ten sam dla każdej kolejności łuków |
| Czas | *O*(*c*·*d*<sup>3</sup>) |
| Pamięć | *O*(*c*) na kolejkę |
| Co gwarantuje | żadna usunięta wartość nie należy do żadnego rozwiązania, więc pusta dziedzina dowodzi, że rozwiązania nie ma; brak pustej dziedziny nie dowodzi, że rozwiązanie istnieje |

Spójność łuków to warunek konieczny, ale nie wystarczający:

- **Mapa w trzech kolorach jest spójna łukowo.** Każdy kolor województwa ma u każdego sąsiada inny kolor jako wsparcie, więc AC-3 nie usuwa nic. Rozwiązania jednak nie ma. Przeszkodą jest cykl siedmiu sąsiadów WP z lekcji 3.5, a tego AC-3 nie widzi, bo patrzy zawsze na jedną parę zmiennych.
- **Dzień `overbooked` traci 22 wartości, ale żadna dziedzina nie zostaje pusta.** AC-3 nie widzi, że dziewięć godzin dostaw chłodzonych nie zmieści się w ośmiu godzinach rampy R1, bo to warunek na wszystkie dostawy chłodzone naraz, a nie na pary.
- **Sudoku: pola z jedną cyfrą tak, cyfry z jednym polem nie.** AC-3 rozwiązuje sudoku `easy` w 6 620 sprawdzeniach. Wykrywa **pola z jedną możliwą cyfrą** (*naked singles*): taką cyfrę usuwa wszystkim sąsiadom pola. W sudoku `medium` zostaje jednak z 51 rozstrzygniętymi polami na 81. Nie widzi **cyfr z jednym możliwym polem** (*hidden singles*). Po AC-3 w wierszu 2 (licząc od 0) cyfra 3 może stać już tylko w polu (2, 5), którego dziedzina to {3, 4}. Każdy łuk patrzy jednak na dwa pola, a z żadnej pary nie wynika, że to pole musi mieć 3. Tę wiedzę daje dopiero „wszystkie różne” jako jedno ograniczenie globalne na cały wiersz.

Spójność łuków to jeden z poziomów spójności:

- **spójność węzłów:** każda wartość spełnia ograniczenia unarne. W lekcji 3.4 zapewnialiśmy ją, budując dziedziny;
- **spójność łuków:** każda wartość ma wsparcie u każdego sąsiada;
- **spójność ścieżek:** każda para spójnych wartości dwóch zmiennych ma wsparcie w każdej trzeciej zmiennej. Pozwala zauważyć na przykład, że trójkąta województw nie da się pokolorować dwoma kolorami, czego spójność łuków nie widzi.

Wyższe poziomy wykrywają więcej sprzeczności, ale kosztują coraz więcej. W praktyce najczęściej używa się spójności łuków i specjalnych algorytmów dla ograniczeń globalnych.

## Częste błędy

1. **Jedno przejście po łukach.** Każdy łuk jest sprawdzany raz, bez dopisywania łuków z powrotem do kolejki. Zmienna, której dziedzina musi zmaleć drugi raz, zostaje z wartościami bez wsparcia.
2. **Łuki dopisywane w złą stronę.** Po zmianie *X* do kolejki trafiają łuki (*X*, *Z*) zamiast (*Z*, *X*). Wsparcie mogły jednak stracić wartości sąsiadów *Z*, a nie wartości *X*.
3. **Wsparcie od każdej wartości.** `revise` zostawia wartość *X* tylko wtedy, gdy pasuje do niej **każda** wartość *Y*. Wystarczy jedna.
4. **Pusta dziedzina, której nikt nie zauważa.** AC-3 nie sprawdza, czy dziedzina została pusta, i zwraca dziedziny z pustą, zamiast zgłosić porażkę.
5. **Łuki w jednym kierunku.** Kolejka startowa zawiera dla każdego ograniczenia tylko łuk (*X*, *Y*). Wartości *Y* bez wsparcia w *X* zostają.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: AC-3 ręcznie

Wypełnij w `task.py` słownik `AC3_DOMAINS` dla problemu z sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje:

- `revise(csp, domains, x, y)` usuwa z `domains[x]` wartości bez wsparcia w `domains[y]`. Zmienia słownik `domains` w miejscu i zwraca `True`, jeśli coś usunęła;
- `ac3(csp, domains=None, arcs=None)` zwraca dziedziny po AC-3 albo `None`, gdy któraś zostanie pusta. Zaczyna od `domains` (domyślnie `csp.domains`) i od kolejki `arcs` (domyślnie wszystkie łuki w obu kierunkach). Pracuje na kopii, więc słownik, który dostała, się nie zmienia.

Parametr `arcs` pozwala użyć `ac3` jako MAC: w notebooku Twoja funkcja dostaje dziedziny po przypisaniu i łuki (*Z*, *X*) do przypisanej zmiennej. `task.py` nie importuje `introai.csp.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/03_games_and_csp/06_ac3
```

Testy sprawdzają `revise` na pojedynczych łukach i porównują wynik `ac3` z wersją wzorcową na pięciu problemach. Wynik nie zależy od kolejności łuków, więc musi się zgadzać dokładnie.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Kosztu.** Wersja ze stosem zamiast kolejki albo bez sprawdzania, czy łuk już czeka w kolejce, daje ten sam wynik, zwykle przy większej liczbie sprawdzeń. Na sudoku `medium` stos robi ich 1,4 raza więcej, a kolejka z powtórzeniami 2,3 raza więcej. Testy przyjmą obie.
- **Kolejności łuków.** Z tego samego powodu: wynik jest jeden.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego łuk (*Y*, *X*) nie wraca do kolejki.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Ile wygenerowanych sudoku AC-3 rozwiązuje sam, bez przeszukiwania, przy 24, 28, 32, 36 i 40 podpowiedziach?
2. MAC czy forward checking: ile przypisań i sprawdzeń kosztuje każde z nich na pięciu problemach?
3. Spójność łuków nie wystarcza: co AC-3 robi z mapą w trzech kolorach i z dniem `overbooked`?

## Pytania kontrolne

1. Dlaczego wynik AC-3 nie zależy od kolejności, w jakiej łuki są zdejmowane z kolejki?
2. Po zmianie dziedziny *X* przy łuku (*X*, *Y*) do kolejki wracają łuki (*Z*, *X*). Dlaczego nie (*X*, *Z*) i dlaczego nie (*Y*, *X*)?
3. Co pokazuje mapa w trzech kolorach o sile i słabości spójności łuków?
4. MAC czy forward checking: co zyskujemy, a co tracimy? Kiedy MAC się opłaca?
5. Czym jest w sudoku cyfra z jednym możliwym polem (*hidden single*) i dlaczego AC-3 z ograniczeniami „≠” jej nie widzi?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: revise</summary>

Zbuduj krotkę wartości `vx` z `domains[x]`, dla których `any(csp.satisfies(x, vx, y, vy) for vy in domains[y])`. Jeśli jest krótsza niż `domains[x]`, zapisz ją w `domains[x]` i zwróć `True`.

</details>

<details>
<summary>Podpowiedź 2: kolejka</summary>

Użyj `collections.deque` i zbioru `queued` z łukami, które czekają w kolejce. Zdejmuj łuki metodą `popleft()` i usuwaj je ze zbioru. Domyślne łuki to `[(x, y) for x in csp.variables for y in csp.neighbours(x)]`, czyli każde ograniczenie w obu kierunkach.

</details>

<details>
<summary>Podpowiedź 3: co dopisać po zmianie</summary>

Gdy `revise(csp, domains, x, y)` zwróci `True`, sprawdź najpierw, czy `domains[x]` jest pusta. Jeśli nie, dla każdego `z` z `csp.neighbours(x)` oprócz `y` dopisz łuk `(z, x)`. Strzałka wskazuje na zmienną, która się zmieniła.

</details>

## Co zapamiętać

- Łuk (*X*, *Y*) jest spójny, gdy każda wartość *X* ma wsparcie w *Y*. AC-3 przywraca spójność wszystkich łuków i dopisuje łuki (*Z*, *X*) po każdej zmianie *X*.
- Wynik AC-3 nie zależy od kolejności łuków. Kosztuje *O*(*c*·*d*<sup>3</sup>).
- MAC to AC-3 po każdym przypisaniu: mniej przypisań kosztem większej liczby sprawdzeń.
- Pusta dziedzina dowodzi braku rozwiązania, ale spójność łuków nie dowodzi jego istnienia. AC-3 patrzy zawsze na dwie zmienne naraz, więc nie widzi nieparzystych cykli, warunków na sumę godzin ani cyfr z jednym możliwym polem.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/03_games_and_csp/06_ac3/](../../../solutions/03_games_and_csp/06_ac3/).
- To ostatnia lekcja o CSP w module 3. Dzień dostaw wraca w opcjonalnej lekcji 4.5, gdzie rozwiązuje go algorytm genetyczny.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 6.2 (propagacja ograniczeń, AC-3, spójność ścieżek i *k*-spójność) i 6.3.2 (MAC).
- A. K. Mackworth, *Consistency in networks of relations*, Artificial Intelligence 8(1), 1977, s. 99–118.
