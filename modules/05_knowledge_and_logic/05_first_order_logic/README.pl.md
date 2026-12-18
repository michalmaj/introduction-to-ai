[English](README.md) | **Polski**

# Lekcja 5.5 — Wprowadzenie do logiki pierwszego rzędu

**Opcjonalna** · Wymagania: 5.3 Wnioskowanie wstecz i system ekspertowy (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz wiedzę o magazynie zdaniami logiki pierwszego rzędu, z obiektami, relacjami i kwantyfikatorami;
- unikniesz dwóch najczęstszych błędów przy kwantyfikatorach;
- znajdziesz ręcznie najogólniejszy unifikator dwóch wyrażeń;
- zaimplementujesz unifikację ze sprawdzaniem wystąpień;
- wyjaśnisz, dlaczego jedna reguła pierwszego rzędu zastępuje dziesiątki tysięcy reguł logiki zdań i kiedy wnioskowanie w przód może się nie zatrzymać.

## Problem

W logice zdań każdy fakt jest osobnym symbolem. Robot z lekcji 5.1 miał symbol W23 dla wody na polu (2, 3) i osobną regułę wilgoci dla każdego pola. W hali 20 × 12 to 240 reguł i 480 symboli, a przecież każda z tych reguł mówi to samo: pole jest wilgotne wtedy i tylko wtedy, gdy na sąsiednim polu stoi woda.

Podobnie w magazynie. Reguła „produkt chłodzony w strefie bez chłodzenia stoi w złym miejscu” w logice zdań wymaga osobnej reguły dla każdej pary produktu i strefy. Dojdzie nowy produkt, trzeba dopisać nowe reguły.

Brakuje słów „każdy” i „któryś” oraz możliwości mówienia o obiektach i relacjach między nimi. To daje **logika pierwszego rzędu**.

## Intuicja

Zamiast symbolu dla każdego pola piszemy relację z argumentami: *Dry*(*c*) znaczy „pole *c* jest suche”, a *Adjacent*(*c*, *n*) „pola *c* i *n* sąsiadują”. Reguła bezpieczeństwa z lekcji 5.2 dla całej hali to jedno zdanie:

> ∀*c* ∀*n* (*Dry*(*c*) ∧ *Adjacent*(*c*, *n*) ⇒ *Safe*(*n*))

Żeby z niej skorzystać, program musi dopasować regułę do faktów. Fakty *Dry*(C1_1) i *Adjacent*(C1_1, C1_2) pasują do przesłanek, gdy *c* = C1_1 i *n* = C1_2. Wtedy wniosek to *Safe*(C1_2). Szukanie takich wartości zmiennych to **unifikacja**, sedno tej lekcji.

## Logika pierwszego rzędu

### Składnia

- **Stałe** nazywają obiekty: Milk, ColdRoom, Robot1. Piszemy je wielką literą.
- **Zmienne** oznaczają dowolny obiekt: *x*, *p*, *z*. Piszemy je małą literą.
- **Symbole funkcyjne** wskazują obiekt na podstawie innych: *Zone*(Robot1) to strefa, w której jest robot, *Mother*(John) to matka Johna.
- **Termy** to stałe, zmienne i symbole funkcyjne z argumentami-termami, np. *Zone*(*x*).
- **Predykaty** mówią o relacjach między obiektami: *Stored*(Milk, ColdRoom) jest prawdziwe albo fałszywe. Predykat z argumentami to **atom**.
- Z atomów budujemy zdania tymi samymi spójnikami co w logice zdań (¬, ∧, ∨, ⇒, ⇔) i dwoma **kwantyfikatorami**:
  - ∀*x* *α* (kwantyfikator ogólny): *α* jest prawdziwe dla każdego obiektu *x*;
  - ∃*x* *α* (kwantyfikator szczegółowy): *α* jest prawdziwe dla co najmniej jednego obiektu *x*.

### Semantyka

Model logiki pierwszego rzędu to zbiór obiektów (**dziedzina**) i **interpretacja**: która stała oznacza który obiekt, które krotki obiektów spełniają który predykat i co zwraca każda funkcja. Zdanie ∀*x* *α* jest prawdziwe w modelu, gdy *α* jest prawdziwe dla każdego obiektu dziedziny podstawionego za *x*. Dla ∃*x* *α* wystarczy jeden obiekt.

### Dwa częste błędy przy kwantyfikatorach

- **∀ łączy się z ⇒.** „Każdy robot ma baterię” to ∀*r* (*Robot*(*r*) ⇒ *HasBattery*(*r*)). Zapis ∀*r* (*Robot*(*r*) ∧ *HasBattery*(*r*)) mówi znacznie więcej: że **każdy obiekt** jest robotem i ma baterię, także mleko i regał.
- **∃ łączy się z ∧.** „Któryś regał jest pusty” to ∃*s* (*Shelf*(*s*) ∧ *Empty*(*s*)). Zapis ∃*s* (*Shelf*(*s*) ⇒ *Empty*(*s*)) jest prawdziwy już wtedy, gdy istnieje cokolwiek, co nie jest regałem, bo implikacja z fałszywą przesłanką jest prawdziwa.

Liczy się też **kolejność kwantyfikatorów**. ∀*r* ∃*s* *Assigned*(*r*, *s*) znaczy „każdy robot ma przydzielone jakieś stanowisko”, a ∃*s* ∀*r* *Assigned*(*r*, *s*) „jest stanowisko, do którego przydzielono wszystkie roboty”. Negacja zamienia kwantyfikatory: ¬∀*x* *α* to ∃*x* ¬*α*, a ¬∃*x* *α* to ∀*x* ¬*α*.

## Baza wiedzy magazynu

Plik [`data/rules/warehouse_storage.txt`](../../../data/rules/warehouse_storage.txt) zawiera 7 reguł i 40 faktów o strefach, regałach i produktach, np.:

```text
On(p, s) & ShelfIn(s, z) => Stored(p, z)
Chilled(p) & Stored(p, z) & Ambient(z) => Misplaced(p)
Reachable(a, b) & Door(b, c) => Reachable(a, c)
On(Milk, ColdRoom1)
```

Reguła ma niejawny kwantyfikator ogólny przed całością: pierwsza znaczy „dla każdego produktu *p*, regału *s* i strefy *z*: jeśli *p* stoi na *s*, a *s* jest w strefie *z*, to *p* jest przechowywany w *z*”. To klauzule określone, jak w lekcji 5.2, tylko ze zmiennymi. W tej bazie nie ma symboli funkcyjnych, a każda zmienna wniosku występuje też w przesłance. Taką bazę nazywa się bazą Datalogu.

Wybór predykatów i stałych to **inżynieria wiedzy**: trzeba zdecydować, o czym baza mówi i na jakim poziomie szczegółu. Na przykład strefa bez chłodzenia jest tu zapisana wprost faktem *Ambient*, bo reguły w tej postaci nie umieją powiedzieć „strefa, która **nie** jest chłodnią”.

## Wnioskowanie

### Propozycjonalizacja

Najprostszy sposób: zamienić każdą regułę na wszystkie jej wersje bez zmiennych, podstawiając za każdą zmienną każdą stałą. Powstaje baza logiki zdań, z którą radzi sobie wnioskowanie z lekcji 5.2. W magazynie jest 31 stałych. Reguła z trzema zmiennymi daje 31<sup>3</sup> = 29 791 reguł bez zmiennych, a wszystkie 7 reguł razem 64 387. Prawie wszystkie są bezużyteczne, np. „jeśli Milk stoi na Dock, a Dock jest w strefie Yogurt, to …”. Z symbolem funkcyjnym termów jest nieskończenie wiele (Zero, *S*(Zero), *S*(*S*(Zero)), …), więc i reguł.

### Uogólniony modus ponens

Lepiej podstawiać tylko to, czego wymagają fakty. Mając fakty *p*<sub>1</sub>′, …, *p*<sub>n</sub>′ i regułę *p*<sub>1</sub> ∧ … ∧ *p*<sub>n</sub> ⇒ *q*, szukamy podstawienia *θ*, z którym każda przesłanka staje się odpowiednim faktem. Wtedy wynika *q* z podstawionymi wartościami. **Podstawienie** *θ* to zbiór par zmienna/term, np. {*p*/Milk, *s*/ColdRoom1}. SUBST(*θ*, *α*) zastępuje w *α* każdą zmienną jej wartością.

### Unifikacja

**Unifikator** dwóch wyrażeń *x* i *y* to podstawienie *θ*, z którym SUBST(*θ*, *x*) = SUBST(*θ*, *y*). Wyrażenia mogą mieć zmienne po obu stronach:

| *x* | *y* | Unifikator |
|---|---|---|
| Knows(John, *x*) | Knows(John, Jane) | {*x*/Jane} |
| Knows(John, *x*) | Knows(*y*, Bill) | {*y*/John, *x*/Bill} |
| Knows(John, *x*) | Knows(*y*, Mother(*y*)) | {*y*/John, *x*/Mother(John)} |
| Knows(John, *x*) | Knows(*x*, Elizabeth) | brak |

Para może mieć wiele unifikatorów. Knows(John, *x*) i Knows(*y*, *z*) unifikuje {*y*/John, *x*/*z*}, ale też {*y*/John, *x*/John, *z*/John}. Pierwszy wiąże tylko to, co trzeba, i jest **najogólniejszym unifikatorem** (MGU): każdy inny powstaje z niego przez dalsze podstawienie. Najogólniejszy unifikator jest jeden, z dokładnością do nazw zmiennych.

Dwa szczegóły:

- **Sprawdzanie wystąpień.** Zmiennej *x* nie da się zunifikować z termem, który ją zawiera, np. z *F*(*x*): żaden skończony term nie spełnia *x* = *F*(*x*). Przed związaniem zmiennej z termem trzeba sprawdzić, czy zmienna w nim nie występuje, także przez wiązania zapisane już w *θ*.
- **Przemianowanie zmiennych** (ang. *standardizing apart*). Ostatnia para w tabeli nie ma unifikatora, bo *x* musiałoby być jednocześnie Johnem i Elizabeth. Ale „John zna każdego” i „każdy zna Elizabeth” to dwa osobne zdania, a ich zmienne tylko przypadkiem nazywają się tak samo. Po zmianie nazwy na *z*17 para Knows(John, *x*) i Knows(*z*17, Elizabeth) ma unifikator {*z*17/John, *x*/Elizabeth}. Dlatego przed każdym użyciem reguły jej zmienne dostają nowe nazwy.

### Pseudokod

Podstawienie *θ* może być „łańcuchowe”: *x* związane z *y*, a *y* z AisleA. Dlatego zmienną związaną w *θ* zawsze sprawdzamy przez jej wartość.

```text
function UNIFY(x, y, θ) returns a substitution that makes x and y identical, or failure
    if θ = failure then return failure
    if x = y then return θ
    if x is a variable then return UNIFY-VAR(x, y, θ)
    if y is a variable then return UNIFY-VAR(y, x, θ)
    if x and y are compounds then
        if their names differ or their numbers of arguments differ then return failure
        for each pair of arguments a, b, in order do
            θ ← UNIFY(a, b, θ)
        return θ
    return failure                                   ▷ e.g. two different constants

function UNIFY-VAR(var, x, θ) returns a substitution or failure
    if var is bound in θ to v then return UNIFY(v, x, θ)
    if x is a variable bound in θ to v then return UNIFY(var, v, θ)
    if OCCURS(var, x, θ) then return failure         ▷ the occurs check
    return θ extended with var/x                     ▷ a new θ; the given one stays as it was

function OCCURS(var, x, θ) returns true or false
    if x = var then return true
    if x is a variable bound in θ to v then return OCCURS(var, v, θ)
    if x is a compound then return true if var occurs in one of its arguments
    return false
```

UNIFY nie zmienia podanego *θ*, tylko zwraca nowe. Ma to znaczenie przy wnioskowaniu w przód: to samo *θ* jest próbowane z wieloma faktami, a nieudana próba nie może zostawić po sobie wiązań.

### Wnioskowanie w przód w logice pierwszego rzędu

Wnioskowanie w przód z lekcji 5.2 przenosi się na reguły ze zmiennymi. W każdej rundzie każda reguła dostaje nowe nazwy zmiennych, a jej przesłanki są dopasowywane po kolei do znanych faktów przez UNIFY. Każde dopasowanie wszystkich przesłanek daje wniosek SUBST(*θ*, *q*). Nowe fakty dochodzą po rundzie, a wnioskowanie kończy się po rundzie, która nic nie dodała.

```text
function FOL-FC(rules, facts) returns all the facts that follow
    repeat
        new ← { }
        for each rule p1 ∧ … ∧ pn ⇒ q in rules do
            give the rule's variables new names
            for each θ that unifies p1, …, pn with some known facts f1, …, fn do
                if SUBST(θ, q) is not a known fact then add it to new
        add new to facts
    until new is empty
    return facts
```

Ta funkcja jest gotowa w pakiecie (`fol_forward_chain`) i w notebooku korzysta z Twojego `unify`.

- **W bazie Datalogu wnioskowanie zawsze się kończy.** Nowe fakty składają się tylko ze stałych bazy, a takich faktów jest skończenie wiele: liczba predykatów razy liczba stałych do potęgi liczby argumentów.
- **Z symbolami funkcyjnymi może się nie skończyć.** Fakt *Nat*(Zero) i reguła *Nat*(*x*) ⇒ *Nat*(*S*(*x*)) dają w każdej rundzie nowy fakt, bez końca. Dlatego pakiet przyjmuje taką regułę tylko z limitem rund.

To nie jest wada tej jednej metody. Wynikanie w logice pierwszego rzędu jest **półrozstrzygalne**: jest procedura, która potwierdzi każdy wniosek, który wynika, ale żadna nie odpowie zawsze „nie”, gdy wniosek nie wynika.

## Dokąd to prowadzi

- **Wnioskowanie wstecz z unifikacją** to podstawa języka Prolog: program to zbiór klauzul określonych, a zapytanie jest dowodzone od celu, jak w lekcji 5.3.
- **Rezolucja z unifikacją** (Robinson 1965) działa dla całej logiki pierwszego rzędu, nie tylko dla klauzul określonych. Na niej opierają się programy dowodzące twierdzeń.
- **Granice modułu 5.** Logika mówi „tak”, „nie” albo „nie wiem”. Nie mówi „prawdopodobnie”, a reguły trzeba napisać ręcznie. [Moduł 6](../../06_uncertainty/README.pl.md) doda prawdopodobieństwo, a [moduł 7](../../07_machine_learning/README.pl.md) pokazuje reguły wyuczone z danych.

## Prześledź ręcznie

### Przykład rozwiązany: unifikacja

Cztery pary z tabeli, porównanie po porównaniu:

<!-- generated:unify-trace example=unify_worked lang=pl -->
**1. Knows(John, x) i Knows(John, Jane)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Knows(John, x) i Knows(John, Jane) | ten sam symbol Knows i tyle samo argumentów: porównujemy je po kolei | {} |
| John i John | identyczne | {} |
| x i Jane | nowe wiązanie x/Jane | {x/Jane} |

Najogólniejszy unifikator: {x/Jane}. Oba wyrażenia przechodzą w Knows(John, Jane).

**2. Knows(John, x) i Knows(y, Bill)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Knows(John, x) i Knows(y, Bill) | ten sam symbol Knows i tyle samo argumentów: porównujemy je po kolei | {} |
| John i y | nowe wiązanie y/John | {y/John} |
| x i Bill | nowe wiązanie x/Bill | {y/John, x/Bill} |

Najogólniejszy unifikator: {y/John, x/Bill}. Oba wyrażenia przechodzą w Knows(John, Bill).

**3. Knows(John, x) i Knows(y, Mother(y))**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Knows(John, x) i Knows(y, Mother(y)) | ten sam symbol Knows i tyle samo argumentów: porównujemy je po kolei | {} |
| John i y | nowe wiązanie y/John | {y/John} |
| x i Mother(y) | nowe wiązanie x/Mother(y) | {y/John, x/Mother(y)} |

Najogólniejszy unifikator: {y/John, x/Mother(John)}. Oba wyrażenia przechodzą w Knows(John, Mother(John)).

**4. Knows(John, x) i Knows(x, Elizabeth)**

| Porównanie | Co się dzieje | θ po porównaniu |
|---|---|---|
| Knows(John, x) i Knows(x, Elizabeth) | ten sam symbol Knows i tyle samo argumentów: porównujemy je po kolei | {} |
| John i x | nowe wiązanie x/John | {x/John} |
| x i Elizabeth | x ma już wartość John, więc porównujemy John i Elizabeth | {x/John} |
| John i Elizabeth | różne symbole John i Elizabeth: porażka | — |

Brak unifikatora.
<!-- /generated -->

W parze 2 zmienna stoi raz po lewej, raz po prawej stronie: UNIFY wiąże zmienną niezależnie od strony. W parze 4 *x* ma już wartość John, więc porównanie *x* z Elizabeth sprowadza się do porównania John z Elizabeth.

### Twoja kolej

**Ćwiczenie 1.** Dla każdego zdania wybierz poprawny zapis:

1. „Każdy produkt chłodzony stoi w chłodni.”
   - a) ∀*p* (*Chilled*(*p*) ∧ *Stored*(*p*, ColdRoom))
   - b) ∀*p* (*Chilled*(*p*) ⇒ *Stored*(*p*, ColdRoom))
   - c) ∃*p* (*Chilled*(*p*) ⇒ *Stored*(*p*, ColdRoom))
2. „Któryś robot się ładuje.”
   - a) ∃*r* (*Robot*(*r*) ⇒ *Charging*(*r*))
   - b) ∀*r* (*Robot*(*r*) ∧ *Charging*(*r*))
   - c) ∃*r* (*Robot*(*r*) ∧ *Charging*(*r*))
3. „Każdy regał stoi w jakiejś strefie.”
   - a) ∀*s* (*Shelf*(*s*) ⇒ ∃*z* *ShelfIn*(*s*, *z*))
   - b) ∃*z* ∀*s* (*Shelf*(*s*) ⇒ *ShelfIn*(*s*, *z*))
   - c) ∀*s* ∀*z* (*Shelf*(*s*) ⇒ *ShelfIn*(*s*, *z*))
4. „Żaden produkt łatwopalny nie stoi przy ładowarkach.”
   - a) ∃*p* (*Flammable*(*p*) ∧ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))
   - b) ∀*p* (*Flammable*(*p*) ⇒ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))
   - c) ∀*p* (¬*Flammable*(*p*) ⇒ ¬∃*z* (*Stored*(*p*, *z*) ∧ *NearCharger*(*z*)))

Wpisz w `task.py` w słowniku `SENTENCES` literę poprawnego zapisu dla każdego zdania.

**Ćwiczenie 2.** Znajdź najogólniejszy unifikator każdej pary:

<!-- generated:unify-trace example=mgu_exercise lang=pl show=inputs -->
1. Stored(x, ColdRoom) i Stored(Milk, z)
2. Near(x, Zone(x)) i Near(Robot1, y)
3. Near(x, Zone(x)) i Near(y, y)
4. Route(x, x) i Route(Dock, AisleA)
5. Path(x, y, x) i Path(y, z, AisleA)
6. Stored(x, y) i Stored(z, z)
<!-- /generated -->

Wpisz w `task.py` listę `MGU`: dla każdej pary słownik {zmienna: term} zapisany tekstem, np. `{"p": "Cable", "s": "AisleA1"}`, albo napis `"failure"`, gdy unifikatora nie ma. Testy przyjmą każdy najogólniejszy unifikator, także łańcuchowy albo z inaczej nazwanymi zmiennymi.

## Własności

| | Unifikacja | Wnioskowanie w przód (Datalog) | Wnioskowanie w przód z symbolami funkcyjnymi |
|---|---|---|---|
| Wynik | najogólniejszy unifikator albo „brak” | wszystkie fakty, które wynikają | coraz więcej faktów |
| Poprawne | tak | tak | tak |
| Zupełne | tak | tak, dla klauzul określonych | każdy wniosek pojawi się w skończonej liczbie rund |
| Kończy się | zawsze | zawsze | nie zawsze |

### Ograniczenia

- **Wynikanie jest półrozstrzygalne.** Z symbolami funkcyjnymi wnioskowanie w przód może trwać bez końca, a gdy wniosek nie wynika, nie ma metody, która zawsze się zatrzyma.
- **Tylko klauzule określone.** Wnioskowanie w przód z tej lekcji jest zupełne dla reguł postaci „koniunkcja ⇒ atom”. Nie wyrazi alternatywy we wniosku ani negacji.
- **Logika nie wyraża niepewności.** Fakt jest prawdziwy albo fałszywy. „Zwykle” i „prawdopodobnie” to temat modułu 6.
- **Bazę wiedzy pisze człowiek.** Brakujący albo błędny fakt daje błędne wnioski, a wnioskowanie tego nie wykryje.

## Częste błędy

1. **Brak sprawdzania wystąpień.** Zmienna *x* zostaje związana z *F*(*x*). Wtedy *x* i *F*(*x*) mają „unifikator”, a podstawienie wartości nigdy się nie kończy.
2. **Sprawdzanie wystąpień bez *θ*.** OCCURS nie zagląda do wartości zmiennych związanych w *θ*. Przy *θ* = {*y*/*G*(*x*)} nie zauważy, że *x* występuje w *F*(*y*).
3. **Zapomniane wiązanie.** Zmienna związana już w *θ* dostaje nowe wiązanie zamiast porównania przez wartość. Wtedy P(*x*, *x*) i P(A, B) się unifikują.
4. **Zmiana *θ* w miejscu.** UNIFY dopisuje wiązania do słownika, który dostało. Nieudana próba zostawia wiązania, a wnioskowanie w przód, które próbuje tego samego *θ* z kolejnymi faktami, gubi wnioski.
5. **`zip` bez liczenia argumentów.** `zip` kończy na krótszej liście, więc P(*x*) unifikuje się z P(*x*, *y*).
6. **Tylko argumenty.** Nazwy predykatów albo funkcji nie są porównywane, więc P(*x*) unifikuje się z Q(*x*).
7. **Zmienna tylko po lewej.** UNIFY wiąże zmienną tylko z pierwszego wyrażenia. Wtedy John nie unifikuje się z *y*.
8. **Wiązanie po drugiej stronie.** UNIFY-VAR sprawdza, czy związana jest zmienna *var*, ale nie, czy związane jest *x*, gdy też jest zmienną. W parze P(*x*, *y*) i P(*y*, *x*) najpierw powstaje *x*/*y*, potem *y* trafia na *x* i sprawdzanie wystąpień znajduje *y* w *x* przez *θ*. Unifikacja zawodzi, choć {*x*/*y*} wystarcza.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe `SENTENCES` i `MGU` z obu ćwiczeń sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` dwie funkcje według pseudokodu:

- `occurs(var, term, theta)`: czy zmienna występuje w termie, także przez wiązania w `theta`;
- `unify(x, y, theta)`: najogólniejszy unifikator `x` i `y`, który rozszerza `theta`, albo `None`.

Termy i atomy pochodzą z modułu `introai.logic.fol`: `Var(name)` to zmienna, `Const(name)` stała, a `Compound(op, args)` atom albo term funkcyjny (`op` to nazwa, `args` krotka argumentów). `parse_term("Knows(John, x)")` buduje wyrażenie z tekstu. Podstawienie to słownik {`Var`: term}. Pomocnicza funkcja `unify_var` jest w pseudokodzie; możesz ją napisać albo zmieścić jej treść w `unify`.

Testy sprawdzają:

- `occurs`, także przez wiązania w `theta`;
- `unify` na przykładach z podręcznika, ze zmienną po każdej stronie, z różnymi nazwami i liczbami argumentów, ze związaną zmienną i z łańcuchem wiązań;
- czy wynik jest najogólniejszym unifikatorem, na przykładach i na losowych parach;
- sprawdzanie wystąpień;
- czy `unify` nie zmienia podanego `theta`;
- czy wnioskowanie w przód z pakietu z Twoim `unify` wyprowadza w magazynie te same fakty co z unifikacją kursu.

`task.py` nie importuje `introai.logic.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/05_knowledge_and_logic/05_first_order_logic
```

Zacznij od `occurs`, potem napisz `unify`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, czym najogólniejszy unifikator różni się od dowolnego unifikatora.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Postaci podstawienia.** Wiązanie może prowadzić do innej związanej zmiennej (*x*/*y*, *y*/AisleA), a zmienne wyniku mogą się inaczej nazywać. Liczy się, czy unifikator jest najogólniejszy.
- **Funkcji `unify_var`.** Testy wywołują tylko `occurs` i `unify`.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz zapisać zdanie z kwantyfikatorami.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.logic.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Twoja unifikacja na parach z podręcznika, przemianowanie zmiennych i sprawdzanie wystąpień.
2. Magazyn: które fakty wynikają i w ilu rundach?
3. Ile reguł logiki zdań zastępuje jedna reguła pierwszego rzędu?
4. Symbol funkcyjny: wnioskowanie, które się nie kończy.
5. Twoja kolej: własne reguły magazynu.

## Pytania kontrolne

1. Dlaczego „każdy robot ma baterię” zapisujemy z ⇒, a „któryś regał jest pusty” z ∧? Co znaczyłyby oba zdania z odwrotnym spójnikiem?
2. Ile reguł bez zmiennych dałaby propozycjonalizacja reguły *Reachable*(*a*, *b*) ∧ *Door*(*b*, *c*) ⇒ *Reachable*(*a*, *c*) przy 31 stałych? Dlaczego wnioskowanie z unifikacją nie musi ich tworzyć?
3. Po co sprawdzanie wystąpień? Co zwróciłaby unifikacja P(*x*, *F*(*x*)) i P(*y*, *y*) bez niego i co stałoby się dalej?
4. Dlaczego reguły dostają nowe nazwy zmiennych przed każdym użyciem? Podaj przykład, w którym bez tego wnioskowanie zgubiłoby wniosek.
5. Dlaczego wnioskowanie w przód w bazie magazynu zawsze się kończy, a z regułą *Nat*(*x*) ⇒ *Nat*(*S*(*x*)) nie? Co to mówi o logice pierwszego rzędu?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: occurs</summary>

Przypadki są cztery: `term == var`; `term` jest zmienną związaną w `theta` (sprawdź jej wartość); `term` jest `Compound` (sprawdź argumenty, np. `any(...)`); w pozostałych `False`.

</details>

<details>
<summary>Podpowiedź 2: nowe θ</summary>

`{**theta, var: x}` tworzy nowy słownik z jednym wiązaniem więcej i nie zmienia `theta`. Nie pisz `theta[var] = x`.

</details>

<details>
<summary>Podpowiedź 3: argumenty</summary>

Najpierw porównaj `x.op` z `y.op` i `len(x.args)` z `len(y.args)`. Dopiero potem przejdź po parach `zip(x.args, y.args)`, przekazując dalej `theta` zwrócone przez poprzednie wywołanie i kończąc na pierwszym `None`.

</details>

## Co zapamiętać

- Logika pierwszego rzędu mówi o obiektach, relacjach i funkcjach; kwantyfikatory pozwalają powiedzieć „każdy” i „któryś”.
- ∀ zwykle łączy się z ⇒, a ∃ z ∧; kolejność kwantyfikatorów zmienia znaczenie.
- Unifikacja znajduje najogólniejsze podstawienie, które czyni dwa wyrażenia identycznymi. Wymaga sprawdzania wystąpień i przemianowania zmiennych reguł.
- Uogólniony modus ponens z unifikacją nie tworzy reguł bez zmiennych, których propozycjonalizacja daje dziesiątki tysięcy.
- W bazie Datalogu wnioskowanie w przód zawsze się kończy, a z symbolami funkcyjnymi może trwać bez końca: wynikanie w logice pierwszego rzędu jest półrozstrzygalne.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/05_knowledge_and_logic/05_first_order_logic/](../../../solutions/05_knowledge_and_logic/05_first_order_logic/).
- To ostatnia lekcja modułu 5. Dalej jest [moduł 6](../../06_uncertainty/README.pl.md): niepewność i prawdopodobieństwo.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 8 (logika pierwszego rzędu) i 9.1–9.3 (propozycjonalizacja, unifikacja, wnioskowanie w przód).
- J. A. Robinson, „A Machine-Oriented Logic Based on the Resolution Principle”, *Journal of the ACM* 12(1), 1965, s. 23–41.
