[English](README.md) | **Polski**

# Lekcja 5.4 — Rezolucja

**Opcjonalna** · Wymagania: 5.3 Wnioskowanie wstecz i system ekspertowy (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zamienisz dowolne zdanie logiki zdań na postać koniunkcyjną (CNF);
- przeprowadzisz ręcznie dowód przez sprzeczność regułą rezolucji;
- zaimplementujesz rezolucję i wyjaśnisz, kiedy kończy pracę;
- porównasz rezolucję, sprawdzanie modeli i DPLL na pytaniach robota z lekcji 5.1;
- wyjaśnisz, czym WalkSAT różni się od DPLL i czego nie potrafi.

## Problem

Robot z lekcji 5.1 pytał bazę wiedzy, czy następne pole jest suche, i sprawdzał wszystkie modele. Każdy nowy symbol podwajał pracę: w hali 5 × 5 jedno pytanie trwałoby minuty. Wnioskowanie w przód z lekcji 5.2 działało w ułamku milisekundy, ale tylko na regułach Horna. Nie umiało wskazać kałuży, bo do tego trzeba rozumować przez eliminację: „woda stoi na jednym z trzech pól, na dwóch jej nie ma, więc stoi na trzecim”.

Matematyk nie sprawdza wszystkich modeli. Wyprowadza wniosek krok po kroku ze zdań, które już ma. Ta lekcja pokazuje jedną regułę wnioskowania, **rezolucję**, która wystarcza do udowodnienia każdego wniosku logiki zdań. Pokazuje też, ile to kosztuje, i dwie metody, które w praktyce działają szybciej.

## Intuicja

Robot stoi na polu (1, 2) i czuje wilgoć. Wie więc, że woda stoi na (1, 1), (1, 3) albo (2, 2):

> W11 ∨ W13 ∨ W22

Na polu (1, 1) robot już stał, więc ¬W11. Te dwa zdania razem dają krótsze:

> W13 ∨ W22

Na (2, 2) też już był, więc ¬W22. Zostaje:

> W13

W każdym kroku jedno zdanie zawiera literał, a drugie jego zaprzeczenie, i oba znikają. Reszta obu zdań przechodzi do wniosku. To jest cała reguła rezolucji. Żeby dało się ją stosować do dowolnych zdań, najpierw zapisujemy je w jednej, prostej postaci.

## Postać koniunkcyjna

- **Literał** to symbol albo jego zaprzeczenie: W13, ¬W11.
- **Klauzula** to alternatywa literałów: W11 ∨ W13 ∨ W22. Pojedynczy literał też jest klauzulą.
- Zdanie jest w **postaci koniunkcyjnej** (*conjunctive normal form*, CNF), gdy jest koniunkcją klauzul: (¬D11 ∨ W12 ∨ W21) ∧ (D11 ∨ ¬W12).

Każde zdanie logiki zdań ma równoważną postać koniunkcyjną. Zamiana ma cztery kroki:

1. **Usuń ⇔:** *α* ⇔ *β* zamień na (*α* ⇒ *β*) ∧ (*β* ⇒ *α*).
2. **Usuń ⇒:** *α* ⇒ *β* zamień na ¬*α* ∨ *β*.
3. **Przesuń ¬ do symboli:** ¬(*α* ∧ *β*) to ¬*α* ∨ ¬*β*, a ¬(*α* ∨ *β*) to ¬*α* ∧ ¬*β* (prawa De Morgana); ¬¬*α* to *α*.
4. **Rozdziel ∨ względem ∧:** (*α* ∧ *β*) ∨ *γ* zamień na (*α* ∨ *γ*) ∧ (*β* ∨ *γ*).

Na końcu każdy człon koniunkcji jest klauzulą. Klauzulę z parą *A* i ¬*A* można pominąć: jest prawdziwa w każdym modelu, więc nic nie mówi.

W kodzie literał to napis, `"W13"` albo `"~W11"`, a klauzula to `frozenset` literałów, bo kolejność literałów w alternatywie nie ma znaczenia. Funkcja `to_cnf(formula)` z modułu `introai.logic.cnf` robi całą zamianę i zwraca zbiór klauzul.

## Reguła rezolucji

Z dwóch klauzul, z których jedna zawiera literał *X*, a druga ¬*X*, wynika klauzula złożona ze wszystkich pozostałych literałów obu:

> (*A*<sub>1</sub> ∨ … ∨ *A*<sub>k</sub> ∨ *X*) oraz (¬*X* ∨ *B*<sub>1</sub> ∨ … ∨ *B*<sub>m</sub>) dają (*A*<sub>1</sub> ∨ … ∨ *A*<sub>k</sub> ∨ *B*<sub>1</sub> ∨ … ∨ *B*<sub>m</sub>)

Nowa klauzula to **rezolwenta**. Reguła jest **poprawna**, czyli rezolwenta wynika z obu klauzul. Rozważ dowolny model, w którym obie klauzule są prawdziwe. Jeśli *X* jest w nim prawdziwe, to ¬*X* fałszywe, więc któreś *B* musi być prawdziwe. Jeśli *X* jest fałszywe, to któreś *A* musi być prawdziwe. W obu przypadkach rezolwenta jest prawdziwa.

Kilka przypadków szczególnych:

- *P* oraz ¬*P* ∨ *Q* (czyli *P* ⇒ *Q*) dają *Q*. To modus ponens z lekcji 5.2: wnioskowanie w przód to rezolucja na klauzulach Horna;
- *X* oraz ¬*X* dają **klauzulę pustą** □. Nie ma w niej żadnego literału, więc nie jest prawdziwa w żadnym modelu. Pojawienie się □ oznacza sprzeczność;
- (*A* ∨ *B*) oraz (¬*A* ∨ ¬*B*) mają dwie pary przeciwnych literałów. Rezolucja usuwa zawsze **jedną** parę, więc daje *B* ∨ ¬*B* albo *A* ∨ ¬*A*, czyli dwie tautologie. Usunięcie obu par naraz dałoby □, a przecież obie klauzule są prawdziwe, gdy *A* jest prawdziwe, a *B* fałszywe.

## Dowód przez sprzeczność

Rezolucja nie wyprowadza każdego wniosku wprost. Z samego *A* nie da się na przykład otrzymać *A* ∨ *B*, choć to wynika. Dlatego dowodzimy nie wprost:

> KB ⊨ *α* wtedy i tylko wtedy, gdy KB ∧ ¬*α* nie ma żadnego modelu.

Zapisujemy KB ∧ ¬*α* w postaci koniunkcyjnej i stosujemy rezolucję do par klauzul tak długo, aż pojawi się □. Wtedy KB ∧ ¬*α* jest sprzeczne, więc *α* wynika z KB. Jeśli nowe klauzule przestają się pojawiać, a □ nie ma, to *α* z KB nie wynika.

Każda rezolwenta składa się z literałów, które już występowały, a *n* symboli daje skończenie wiele różnych klauzul. Nowe klauzule kiedyś więc się skończą i przeszukiwanie zawsze się zatrzymuje.

### Pseudokod

```text
function PL-RESOLUTION(KB, α) returns true or false
    clauses ← the clauses of KB ∧ ¬α in CNF
    loop do
        new ← { }
        for each pair of different clauses Ci, Cj in clauses do
            resolvents ← PL-RESOLVE(Ci, Cj)
            if □ ∈ resolvents then return true             ▷ a contradiction: α follows
            new ← new ∪ resolvents
        if new ⊆ clauses then return false                 ▷ nothing new: α does not follow
        clauses ← clauses ∪ new

function PL-RESOLVE(Ci, Cj) returns a set of clauses
    resolvents ← { }
    for each literal L in Ci whose negation ¬L is in Cj do
        R ← (Ci − {L}) ∪ (Cj − {¬L})
        if R has no pair A, ¬A then add R to resolvents    ▷ tautologies never help
    return resolvents
```

Zwróć uwagę na warunek zakończenia. Gdy *α* nie wynika, ostatnia runda nadal tworzy rezolwenty, tyle że wszystkie już są w zbiorze. Dlatego pytamy, czy pojawiło się coś **nowego**, a nie czy powstała jakakolwiek rezolwenta.

### Poprawność i zupełność

- **Poprawność.** Każda rezolwenta wynika z klauzul, z których powstała, więc jeśli rezolucja dojdzie do □, to KB ∧ ¬*α* naprawdę jest sprzeczne.
- **Zupełność refutacyjna.** Jeśli zbiór klauzul jest sprzeczny, rezolucja dojdzie do □. To twierdzenie o rezolucji (w AIMA *ground resolution theorem*). Intuicja dowodu: gdy □ się nie pojawia, z nasyconego zbioru klauzul da się zbudować model, przypisując symbole po kolei. Zbiór klauzul ma więc model i nie jest sprzeczny.

Razem: PL-RESOLUTION odpowiada „tak” dokładnie wtedy, gdy *α* wynika z KB.

### Koszt

Rezolucja szybko znajduje krótki dowód, gdy wniosek wynika. Gdy nie wynika, musi wytworzyć **wszystkie** klauzule, jakie się da, zanim powie „nie”. Robot w hali 4 × 4 po trzech odwiedzonych polach pyta, czy (1, 4) jest bezpieczne. Odpowiedź brzmi „nie wiadomo”, a rezolucja wytwarza 145 klauzul. Po czterech polach takich klauzul jest 302, po pięciu 1197, po sześciu 2535, a później ponad 3000. Dowód, że następne pole jest bezpieczne, kosztuje w tym czasie od 10 do 125 klauzul i zawsze kończy się w dwóch rundach.

## DPLL: sprytniejsze sprawdzanie modeli

Do pytania „czy KB ∧ ¬*α* ma model?” można też podejść od strony modeli, jak w lekcji 5.1, tylko sprytniej. Algorytm **DPLL** (Davis, Putnam, Logemann, Loveland) przypisuje symbole po kolei, jak backtracking z lekcji 3.5, i korzysta z postaci koniunkcyjnej:

- **wczesne zakończenie:** klauzula jest prawdziwa, gdy prawdziwy jest jeden jej literał, a cała formuła jest fałszywa, gdy fałszywa jest jedna klauzula. Nie trzeba czekać na pełne przypisanie;
- **klauzule jednostkowe:** gdy w klauzuli został jeden nieprzypisany literał, a pozostałe są fałszywe, ten literał musi być prawdziwy. Przypisanie jest wymuszone, bez zgadywania. To odpowiednik forward checking z lekcji 3.5;
- **podział:** gdy nic nie jest wymuszone, wybierz symbol, spróbuj prawdy, a jeśli to zawiedzie, fałszu.

AIMA dodaje jeszcze **symbole czyste** (występujące tylko z jednym znakiem), które też można przypisać bez zgadywania. Wersja w pakiecie kursu tego nie robi.

DPLL odpowiada na wszystkie pytania robota w hali 4 × 4 w 5 ms. W hali 5 × 5, w której w lekcji 5.1 zabrakło czasu, odwiedza 12 z 21 suchych pól i wskazuje wodę na (2, 5) i (3, 3) w 8 ms, przy pytaniach do 29 symboli. Nadal jednak utyka: DPLL odpowiada szybciej, ale nie wie więcej niż sprawdzanie modeli.

## WalkSAT: przeszukiwanie lokalne

**WalkSAT** szuka modelu jak min-conflicts z lekcji 4.1:

1. Zacznij od losowego przypisania.
2. Dopóki jakaś klauzula jest fałszywa, wybierz losowo jedną z nich i zmień wartość jednego z jej symboli: z prawdopodobieństwem *p* losowego, a w pozostałych przypadkach tego, po którego zmianie najmniej klauzul będzie fałszywych.
3. Po ustalonej liczbie zmian poddaj się.

WalkSAT często znajduje model bardzo szybko. Kiedy go nie znajdzie, nie wiadomo jednak, czy modelu nie ma, czy szukał za krótko. Nie może więc udowodnić sprzeczności, a dowód, że *α* wynika z KB, wymaga właśnie tego.

## SAT jako narzędzie

Pytanie „czy formuła w postaci koniunkcyjnej ma model?” to problem **SAT**. Wiele zadań da się zapisać jako SAT, a programy rozwijające DPLL, tzw. solwery SAT, rozwiązują formuły o bardzo wielu zmiennych.

Trudność zależy od stosunku liczby klauzul *m* do liczby symboli *n*. W losowych formułach z trzema literałami w klauzuli (3-SAT) przy małym *m*/*n* modeli jest mnóstwo i łatwo któryś znaleźć. Przy dużym *m*/*n* sprzeczność wychodzi szybko. Najtrudniej jest pośrodku, w okolicy *m*/*n* ≈ 4,26, gdzie mniej więcej połowa formuł jest spełnialna (Mitchell, Selman i Levesque 1992; Crawford i Auton 1996). W eksperymencie 4 sprawdzisz to sam.

## Prześledź ręcznie

### Przykład rozwiązany: postać koniunkcyjna

Reguła wilgoci dla narożnego pola (1, 1):

<!-- generated:cnf-steps example=cnf_worked lang=pl -->
Formuła: D11 ⇔ (W12 ∨ W21).

| Krok | Formuła po kroku |
|---|---|
| 1. usuń ⇔ | (D11 ⇒ (W12 ∨ W21)) ∧ ((W12 ∨ W21) ⇒ D11) |
| 2. usuń ⇒ | (¬D11 ∨ W12 ∨ W21) ∧ (¬(W12 ∨ W21) ∨ D11) |
| 3. przesuń ¬ do symboli | (¬D11 ∨ W12 ∨ W21) ∧ ((¬W12 ∧ ¬W21) ∨ D11) |
| 4. rozdziel ∨ względem ∧ | (¬D11 ∨ W12 ∨ W21) ∧ (¬W12 ∨ D11) ∧ (¬W21 ∨ D11) |

Klauzule (kolejność literałów w klauzuli nie ma znaczenia):

1. ¬D11 ∨ W12 ∨ W21
2. D11 ∨ ¬W12
3. D11 ∨ ¬W21
<!-- /generated -->

### Przykład rozwiązany: dowód przez sprzeczność

Robot stoi na suchym polu (1, 1). Czy na (2, 1) nie ma wody?

<!-- generated:resolution-trace example=resolution_worked lang=pl -->
Baza wiedzy KB: ¬D11; D11 ⇔ (W12 ∨ W21). Pytanie: ¬W21.

Klauzule KB ∧ ¬(¬W21) w postaci CNF:

1. ¬D11
2. ¬D11 ∨ W12 ∨ W21
3. D11 ∨ ¬W12
4. D11 ∨ ¬W21
5. W21 (z zaprzeczenia pytania)

| Klauzula | Rezolwenta klauzul | Rezolwenta |
|---|---|---|
| 6 | 4 i 5 | D11 |
| 7 | 1 i 6 | □ |

Klauzula pusta □ to sprzeczność, więc KB ⊨ ¬W21.
<!-- /generated -->

Klauzula 6 to rezolwenta klauzul 4 i 5: para ¬W21 i W21 znika, zostaje D11. Klauzule 1 i 6 to D11 i ¬D11, więc dają □. Takich par jest więcej, np. klauzule 1 i 4 dają ¬W21, a ta z klauzulą 5 też daje □. Każda kolejność, która kończy się klauzulą pustą, jest dowodem.

### Twoja kolej

**Ćwiczenie 1.** Zamień na postać koniunkcyjną:

<!-- generated:cnf-steps example=cnf_exercise lang=pl show=inputs -->
Formuła: (P ⇒ Q) ⇔ R.
<!-- /generated -->

Wpisz w `task.py` listę `CNF`, w której każda klauzula jest zbiorem literałów, np. `{"P", "~Q"}` oznacza *P* ∨ ¬*Q*. Testy przyjmą każdą równoważną postać koniunkcyjną.

**Ćwiczenie 2.** W lekcji 5.1 znalazłeś przez sprawdzanie modeli, że w hali 3 × 4 woda stoi na (1, 3). Udowodnij to rezolucją. Część bazy robota i zaprzeczenie pytania w postaci koniunkcyjnej:

<!-- generated:resolution-trace example=resolution_exercise lang=pl show=inputs -->
Baza wiedzy KB: ¬W11; ¬W22; D12; D12 ⇔ (W11 ∨ W13 ∨ W22); ¬D21; D21 ⇔ (W11 ∨ W22 ∨ W31). Pytanie: W13.

Klauzule KB ∧ ¬W13 w postaci CNF:

1. ¬W11
2. ¬W22
3. D12
4. ¬D12 ∨ W11 ∨ W13 ∨ W22
5. D12 ∨ ¬W11
6. D12 ∨ ¬W13
7. D12 ∨ ¬W22
8. ¬D21
9. ¬D21 ∨ W11 ∨ W22 ∨ W31
10. D21 ∨ ¬W11
11. D21 ∨ ¬W22
12. D21 ∨ ¬W31
13. ¬W13 (z zaprzeczenia pytania)
<!-- /generated -->

Wpisz w `task.py` listę `PROOF` z krokami `(i, j, rezolwenta)`: rezolwenta klauzul *i* oraz *j*, zapisana jako zbiór literałów. Pierwsza rezolwenta dostaje numer 14, następna 15 i tak dalej, więc kolejne kroki mogą z nich korzystać. Ostatnia rezolwenta to klauzula pusta `set()`. Wystarczą cztery kroki, ale testy przyjmą każdy poprawny dowód.

## Własności

| | Rezolucja | DPLL | WalkSAT |
|---|---|---|---|
| Odpowiada na pytanie | czy KB ∧ ¬*α* jest sprzeczne | czy formuła ma model | gdzie jest model |
| Poprawna | tak | tak | tak (znaleziony model jest modelem) |
| Zupełna | tak (refutacyjnie) | tak | nie: nie wykaże, że modelu nie ma |
| Czas w najgorszym przypadku | wykładniczy | wykładniczy | ograniczony liczbą zmian |
| Pamięć | wszystkie wytworzone klauzule | jedno częściowe przypisanie | jedno przypisanie |

### Ograniczenia

- **Gdy wniosek nie wynika, rezolucja musi wytworzyć wszystkie klauzule.** Może ich być wykładniczo wiele.
- **Postać koniunkcyjna bywa dużo dłuższa od zdania.** Rozdzielanie alternatywy względem koniunkcji może zwielokrotnić liczbę klauzul.
- **WalkSAT nie wykaże, że modelu nie ma.** Nieudane poszukiwanie niczego nie dowodzi.
- **To tylko logika zdań.** Każdy fakt o każdym obiekcie to osobny symbol. O obiektach i relacjach mówi logika pierwszego rzędu z lekcji 5.5.

## Częste błędy

1. **Dwie pary naraz.** Gdy klauzule mają dwie pary przeciwnych literałów, obie znikają w jednej rezolwencie. Z (*A* ∨ *B*) oraz (¬*A* ∨ ¬*B*) wychodzi wtedy □, choć obie klauzule mogą być prawdziwe.
2. **Połowa pary zostaje.** Z jednej klauzuli usuwamy *L*, ale z drugiej nie usuwamy ¬*L*. Rezolwenta zawiera wtedy ¬*L* i jest słabsza, niż powinna. Dowód nie dochodzi do □.
3. **Zapomniane zaprzeczenie pytania.** Do klauzul KB trafia *α* zamiast ¬*α*. Rezolucja sprawdza wtedy, czy KB ∧ *α* jest sprzeczne, czyli zupełnie inną rzecz.
4. **Jedna runda.** Do rezolwent nie stosuje się już rezolucji z innymi klauzulami. Działa to tylko przy dowodach w jednym kroku.
5. **Czekanie na pustą rundę.** Pętla kończy się dopiero wtedy, gdy runda nie wytworzy żadnej rezolwenty. Gdy wniosek nie wynika, po pewnym czasie każda runda wytwarza już tylko stare rezolwenty i pętla nigdy się nie kończy.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe `CNF` i `PROOF` z obu ćwiczeń sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje według pseudokodu:

- `resolve(c1, c2)`: zbiór wszystkich rezolwent dwóch klauzul;
- `pl_resolution(kb, query)`: czy zapytanie wynika z bazy, dowodem przez sprzeczność.

Literał to napis `"W12"` albo `"~W12"`, a funkcja `negate(literal)` zamienia jeden na drugi. Klauzula to `frozenset` literałów, a `frozenset()` to klauzula pusta. Klauzule zbieraj w zbiorze (`set`), więc każda musi być `frozenset`: zwykły `set` nie może być elementem zbioru. `kb` i `query` to formuły z lekcji 5.1. Klauzule KB ∧ ¬*α* daje `to_cnf(And(kb, Not(query)))`.

Testy sprawdzają:

- `resolve` na przykładach, w tym z dwiema parami przeciwnych literałów, oraz na losowych klauzulach, czy każda rezolwenta wynika z obu klauzul;
- `pl_resolution` na przykładach (dowody w kilku krokach, sprzeczna baza, pytanie o symbol spoza bazy, pytanie prawdziwe w każdym modelu) i na losowych bazach, porównując wynik z DPLL;
- czy `pl_resolution` kończy pracę, gdy zapytanie nie wynika;
- czy robot z lekcji 5.1 z Twoją rezolucją odwiedza w małej hali te same pola co robot kursu.

`task.py` nie importuje `introai.logic.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/05_knowledge_and_logic/04_resolution
```

Zacznij od `resolve`: testy `pl_resolution` najpierw sprawdzają, czy `resolve` działa.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego rezolucja dowodzi nie wprost i dlaczego zawsze kończy pracę.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Pomijania tautologii.** Pseudokod pomija rezolwenty z parą *A* i ¬*A*, ale testy przyjmą też wersję, która je zostawia. Działa ona poprawnie, tylko wolniej.
- **Kolejności par i postaci CNF.** Pary klauzul można brać w dowolnej kolejności. W części A liczy się znaczenie klauzul, a nie ich zapis.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków. Jeśli test zgłasza zbyt długie działanie, a warunek zakończenia jest dobry, bierz każdą parę klauzul tylko raz (`itertools.combinations`) i pomijaj tautologie.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego rezolucja jest zupełna.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.logic.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Ile klauzul wytwarza rezolucja przy krótkim dowodzie, a ile, gdy wniosek nie wynika?
2. Jak drogie są pytania robota w hali 4 × 4, gdy odpowiada na nie rezolucja?
3. Sprawdzanie modeli, rezolucja i DPLL na tych samych pytaniach; DPLL w hali 5 × 5.
4. Losowe formuły 3-SAT: gdzie DPLL ma najtrudniej i co potrafi WalkSAT?
5. Twoja kolej: własna baza wiedzy i pytanie.

## Pytania kontrolne

1. Dlaczego rezolucja dowodzi *α* nie wprost, szukając sprzeczności w KB ∧ ¬*α*, zamiast wyprowadzać *α* z KB?
2. Dlaczego dowód, że pole jest bezpieczne, jest tani, a odpowiedź „nie wiadomo” coraz droższa?
3. Wnioskowanie w przód z lekcji 5.2 to szczególny przypadek rezolucji. Na czym ono polega i dlaczego działa w czasie liniowym, a ogólna rezolucja nie?
4. Robot chce wiedzieć, czy pole jest bezpieczne. Którego z algorytmów może do tego użyć: DPLL czy WalkSAT? Dlaczego?
5. Dlaczego losowe formuły 3-SAT są najtrudniejsze dla DPLL w okolicy 4,26 klauzuli na symbol, a łatwe przy dużo mniejszym i dużo większym stosunku?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: resolve</summary>

Przejdź po literałach `c1`. Dla literału `lit` sprawdź, czy `negate(lit) in c2`. Jeśli tak, rezolwenta to `(c1 - {lit}) | (c2 - {negate(lit)})`. Każdą rezolwentę zamień na `frozenset` i dodaj do zbioru wyników.

</details>

<details>
<summary>Podpowiedź 2: pary klauzul</summary>

`itertools.combinations(list(clauses), 2)` daje każdą parę różnych klauzul dokładnie raz. Nie zmieniaj zbioru `clauses` w trakcie przechodzenia po parach: nowe klauzule zbieraj w osobnym zbiorze `new` i dołącz je po rundzie.

</details>

<details>
<summary>Podpowiedź 3: kiedy skończyć</summary>

Po rundzie porównaj `new` z `clauses`. Gdy `new <= clauses` (każda nowa klauzula już była), dalsze rundy nic nie dadzą i odpowiedź brzmi `False`.

</details>

## Co zapamiętać

- Każde zdanie logiki zdań ma postać koniunkcyjną: koniunkcję klauzul, czyli alternatyw literałów.
- Rezolucja z klauzul z parą *X* i ¬*X* tworzy klauzulę z pozostałych literałów. Jest poprawna, a dowodząc nie wprost, także zupełna.
- KB ⊨ *α* wtedy i tylko wtedy, gdy z klauzul KB ∧ ¬*α* da się wyprowadzić □.
- Gdy wniosek nie wynika, rezolucja musi wytworzyć wszystkie klauzule, a tych może być wykładniczo wiele.
- DPLL to backtracking ze wczesnym zakończeniem i klauzulami jednostkowymi. WalkSAT to przeszukiwanie lokalne, które znajduje modele, ale nie wykaże, że ich nie ma.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/05_knowledge_and_logic/04_resolution/](../../../solutions/05_knowledge_and_logic/04_resolution/).
- Lekcja 5.5 przechodzi do logiki pierwszego rzędu: jedna reguła zamiast reguły dla każdego pola hali.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 7.5 (rezolucja, postać koniunkcyjna) i 7.6 (DPLL, WalkSAT, losowe problemy SAT).
- J. A. Robinson, „A Machine-Oriented Logic Based on the Resolution Principle”, *Journal of the ACM* 12(1), 1965, s. 23–41.
- M. Davis, H. Putnam, „A Computing Procedure for Quantification Theory”, *Journal of the ACM* 7(3), 1960, s. 201–215.
- M. Davis, G. Logemann, D. Loveland, „A Machine Program for Theorem-Proving”, *Communications of the ACM* 5(7), 1962, s. 394–397.
- B. Selman, H. Kautz, B. Cohen, „Noise Strategies for Improving Local Search”, *Proceedings of AAAI-94*, 1994.
- D. Mitchell, B. Selman, H. Levesque, „Hard and Easy Distributions of SAT Problems”, *Proceedings of AAAI-92*, 1992.
- J. M. Crawford, L. D. Auton, „Experimental Results on the Crossover Point in Random 3-SAT”, *Artificial Intelligence* 81, 1996, s. 31–57.
