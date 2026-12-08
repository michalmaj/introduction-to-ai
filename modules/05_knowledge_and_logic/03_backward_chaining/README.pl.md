[English](README.md) | **Polski**

# Lekcja 5.3 — Wnioskowanie wstecz i system ekspertowy

**Core** · Wymagania: 5.2 Reguły i wnioskowanie w przód (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- prześledzisz wnioskowanie wstecz od celu do obserwacji i przedstawisz je jako drzewo AND-OR;
- zaimplementujesz wnioskowanie wstecz, które pyta użytkownika tylko o potrzebne obserwacje i nie zapętla się na cyklach reguł;
- zbudujesz wyjaśnienia „dlaczego pytasz?” i „jak do tego doszedłeś?”;
- porozmawiasz ze swoim systemem ekspertowym o zepsutym robocie;
- wyjaśnisz, gdzie kończą się możliwości podejścia symbolicznego.

## Problem

Operator dzwoni do serwisu: robot w hali źle działa. Serwisant nie każe mu opisać wszystkich 17 rzeczy, które da się sprawdzić. Zaczyna od podejrzenia i pyta tylko o to, co potrzebne: „Czy lampka baterii świeci na czerwono? Czy ładowanie trwa dłużej niż zwykle?”. Gdy operator pyta „a po co to panu?”, serwisant wyjaśnia, co sprawdza. Na końcu mówi, co naprawić i dlaczego.

Tak działa **system ekspertowy**: baza reguł (wiedza serwisanta z lekcji 5.2), mechanizm wnioskowania i rozmowa z użytkownikiem. W lekcji 5.2 wnioskowanie w przód potrzebowało wszystkich obserwacji z góry. Tutaj odwracamy kierunek.

## Intuicja

Serwisant zakłada: „może trzeba wymienić baterię?”. Żeby to potwierdzić, potrzebuje zużytej baterii. Żeby potwierdzić zużytą baterię, potrzebuje usterki zasilania i świecącej diody ładowarki. Usterka zasilania wymaga czerwonej lampki i wolnego ładowania. O te rzeczy, których nie da się wywnioskować z reguł, pyta operatora.

Jeśli którejś przesłanki nie da się potwierdzić, serwisant porzuca tę drogę i próbuje następnej hipotezy. Odpowiedzi, które już zna, pamięta i nie pyta drugi raz.

To jest **wnioskowanie wstecz**: od celu do faktów, sterowane pytaniem.

## Model formalny i pseudokod

### Drzewo AND-OR

Żeby udowodnić cel, wystarczy **jedna** reguła, która go wnioskuje: cel to węzeł LUB, z jedną gałęzią na każdą swoją regułę. Reguła potrzebuje **wszystkich** swoich przesłanek: reguła to węzeł I, z jedną gałęzią na każdą przesłankę. Dowodzenie celu to przeszukiwanie w głąb, jak w module 2, tylko po drzewie AND-OR, którego węzłami są cele i reguły, a nie stany.

Rysunek pokazuje drzewo dla reguł z przykładu rozwiązanego niżej. Prostokąty to cele (węzły LUB), zaokrąglone węzły to reguły (węzły I). Cel *g* ma dwie reguły, więc wystarczy, że uda się jedna z nich; reguła *c* ∧ *d* ⇒ *g* potrzebuje zarówno *c*, jak i *d*.

```mermaid
flowchart TD
    G["g"] --> R1(["c ∧ d ⇒ g"])
    G --> R2(["e ⇒ g"])
    R1 --> C["c"]
    R1 --> D["d"]
    R2 --> E["e"]
    C --> R3(["a ⇒ c"])
    D --> R4(["b ⇒ d"])
    E --> R5(["f ⇒ e"])
    R3 --> A["a ?"]
    R4 --> B["b ?"]
    R5 --> F["f ?"]
```

Znak zapytania oznacza obserwację: symbol, którego nie wnioskuje żadna reguła. O niego system pyta użytkownika.

### Strategia

Zasady, które stosuje system z tej lekcji:

- **Obserwacja:** zapytaj `ask(obserwacja, łańcuch)` co najwyżej raz i zapamiętaj odpowiedź. `łańcuch` to cele od celu głównego w dół do celu, którego reguła potrzebuje tej obserwacji.
- **Cel wnioskowany:** próbuj reguł, które go wnioskują, w kolejności z pliku. Przesłanki dowodź od lewej. Przy pierwszej przesłance, której nie da się udowodnić, porzuć regułę i weź następną.
- **Cykl:** cel, który już jest dowodzony wyżej w łańcuchu, nie udaje się. Bez tego reguły *a* ⇒ *b* i *b* ⇒ *a* dowodziłyby się nawzajem w nieskończoność.

Przy tych zasadach wnioskowanie wstecz dowodzi celu dokładnie wtedy, gdy wnioskowanie w przód z obserwacji, na które odpowiedź brzmiałaby „tak”, wyprowadziłoby ten cel. Różnica polega na tym, o co trzeba zapytać: tylko o obserwacje leżące na badanych drogach.

### Dowód i wyjaśnienia

Udany dowód to drzewo: dla celu reguła i dowody jej przesłanek, dla obserwacji odpowiedź „tak”. Z niego bierzemy wyjaśnienie **„jak?”**, czyli dowód wypisany od góry:

```text
replace_battery: from battery_worn
  battery_worn: from power_fault and charger_led_on
    power_fault: from battery_light_red and charging_slow
      battery_light_red: observed
      charging_slow: observed
    charger_led_on: observed
```

Wyjaśnienie **„dlaczego pytasz?”** to łańcuch celów w chwili pytania: „próbuję ustalić *power_fault*, które jest potrzebne do *battery_worn*, które jest potrzebne do *replace_battery*”.

### Pseudokod

```text
function BACKWARD-CHAIN(rules, goal, ask) returns a proof or failure
    answers ← empty map                                      ▷ remembered answers
    return PROVE(goal, chain = [])

function PROVE(fact, chain) returns a proof or failure
    if fact is in chain then return failure                  ▷ a cycle
    if no rule concludes fact then                           ▷ an observation
        if fact is not in answers then answers[fact] ← ask(fact, chain)
        return OBSERVED(fact) if answers[fact] else failure
    for each rule r concluding fact, in order do
        proofs ← empty list
        for each premise p of r, from left to right do
            q ← PROVE(p, chain + [fact])
            if q is failure then stop trying r
            append q to proofs
        if every premise was proved then return PROOF(fact, r, proofs)
    return failure

function EXPLAIN(proof, depth = 0) returns lines
    if proof is an observation then return [indent(depth) + fact + ": observed"]
    lines ← [indent(depth) + fact + ": from " + the premises of its rule, joined by " and "]
    for each premise proof q do append EXPLAIN(q, depth + 1) to lines
    return lines
```

### System ekspertowy

**System ekspertowy** to program, który rozwiązuje problemy z wąskiej dziedziny na podstawie wiedzy zapisanej przez ekspertów. Ma trzy części: bazę wiedzy (reguły), mechanizm wnioskowania i rozmowę z użytkownikiem. Najsłynniejszym przykładem jest MYCIN, zbudowany w latach 70. na Uniwersytecie Stanforda. Na podstawie kilkuset reguł i wnioskowania wstecz rozpoznawał bakterie wywołujące ciężkie zakażenia i dobierał antybiotyki. Odpowiadał na pytania „dlaczego?” i „jak?”, a niepewność wyrażał współczynnikami pewności. Choć działał, nigdy nie był rutynowo używany przy pacjentach.

### Ograniczenia podejścia symbolicznego

- **Kruchość.** System wie tylko to, co jest w regułach. Poza nimi milczy albo myli się z pełną pewnością: w eksperymencie 3 jedna błędna obserwacja daje pewną, błędną diagnozę z przekonującym wyjaśnieniem.
- **Wąskie gardło pozyskiwania wiedzy.** Każdą regułę ktoś musi wymyślić, zapisać i sprawdzić. Dla prawdziwych urządzeń to tysiące reguł, które trudno utrzymać w zgodzie.
- **Brak niepewności.** W czystej logice obserwacja jest prawdziwa albo fałszywa. Nie da się powiedzieć „czujnik zwykle ma rację”. MYCIN dodawał do reguł współczynniki pewności, a [moduł 6](../../06_uncertainty/README.pl.md) doda prawdopodobieństwo.
- **Brak zdrowego rozsądku.** System nie wie rzeczy oczywistych dla człowieka, jeśli nikt ich nie zapisał.
- **Monotoniczność.** Nowa informacja nie odbiera wniosków, więc wyjątki trzeba przewidzieć w regułach.

[Moduł 7](../../07_machine_learning/README.pl.md) pokazuje drugie podejście: reguły i modele uczone z danych.

## Prześledź ręcznie

### Przykład rozwiązany

<!-- generated:bc-trace example=bc_worked lang=pl -->
Reguły:

1. c ∧ d ⇒ g
2. e ⇒ g
3. a ⇒ c
4. b ⇒ d
5. f ⇒ e

Cel: g. Odpowiedzi użytkownika: a tak, b nie, f tak.

| Pytanie | Obserwacja | Łańcuch celów („dlaczego?”) | Odpowiedź |
|---|---|---|---|
| 1 | a | g → c | tak |
| 2 | b | g → d | nie |
| 3 | f | g → e | tak |

Cel g wynika z reguły 2. Dowód („jak?”):

```text
g: from e
  e: from f
    f: observed
```
<!-- /generated -->

Reguła 1 zawodzi, bo *d* wymaga *b*, a odpowiedź brzmi „nie”. System porzuca ją i próbuje reguły 2. Zwróć uwagę na łańcuchy: przy pytaniu o *a* system dowodzi *c* dla celu *g*, przy pytaniu o *f* dowodzi *e*.

### Twoja kolej

<!-- generated:bc-trace example=bc_exercise lang=pl show=inputs -->
Reguły:

1. d ∧ e ⇒ g
2. f ⇒ g
3. a ∧ b ⇒ d
4. c ⇒ d
5. b ∧ h ⇒ e
6. c ⇒ f

Cel: g. Odpowiedzi użytkownika: a tak, b nie, c tak, h tak.
<!-- /generated -->

Wpisz w `task.py`:

- `QUESTIONS`: obserwacje, o które system zapyta, w kolejności;
- `WHY`: łańcuch celów przekazany do `ask`, gdy system pyta o *c*;
- `HOW`: linie wyjaśnienia `explain` dla dowodu *g*.

### Rozmowa z systemem

Po napisaniu części B porozmawiaj ze swoim systemem w terminalu:

```bash
uv run python modules/05_knowledge_and_logic/03_backward_chaining/consult.py
```

Pomyśl o robocie z jakąś usterką i odpowiadaj `yes` albo `no`; `why` pokaże, co system próbuje ustalić. Z flagą `--reference` rozmawiasz z wersją kursu. Z opcją `--rules PLIK` system używa reguł z Twojego pliku zamiast `data/rules/robot_diagnostics.txt`; celami są wtedy wnioski, których żadna reguła nie używa jako przesłanki, w kolejności z pliku.

## Własności

| | Wnioskowanie wstecz | Wnioskowanie w przód (5.2) |
|---|---|---|
| Kierunek | od celu do obserwacji | od obserwacji do wniosków |
| O co pyta | tylko o obserwacje na badanych drogach | potrzebuje wszystkich obserwacji z góry |
| Wynik | dowód jednego celu | wszystkie wnioski |
| Poprawne i zupełne dla reguł Horna | tak (z ochroną przed cyklami) | tak |
| Koszt | zależy od liczby dróg do celu; drogi wspólne dla kilku celów bywają powtarzane | liniowy z indeksem |

## Częste błędy

1. **Brak ochrony przed cyklami.** Cel, który jest już dowodzony wyżej, jest dowodzony od nowa. Reguły *a* ⇒ *b* i *b* ⇒ *a* dają nieskończoną rekurencję.
2. **Pytanie o to, co da się wywnioskować.** System pyta użytkownika także o cele, które wnioskują reguły, zamiast je udowodnić.
3. **To samo pytanie dwa razy.** Odpowiedzi nie są zapamiętywane, więc obserwacja potrzebna w dwóch regułach jest zadana dwa razy.
4. **Jedna przesłanka wystarcza.** Reguła uchodzi za udowodnioną, gdy udało się udowodnić jedną przesłankę.
5. **Łańcuch bez celu głównego.** Do `ask` trafia łańcuch bez pierwszego celu, więc „dlaczego?” nie mówi, po co system w ogóle zaczął.
6. **Dowód bez przesłanek.** Dowód celu zapamiętuje regułę, ale nie dowody jej przesłanek, więc wyjaśnienie „jak?” urywa się po jednym kroku.
7. **Płaskie wyjaśnienie.** `explain` wypisuje linie przesłanek bez wcięć, więc nie widać, co z czego wynika.
8. **Zapamiętane porażki.** System zapamiętuje nie tylko odpowiedzi, ale też cele, których nie udało się udowodnić. Cel, który zawiódł tylko dlatego, że jego dowód wracał do celu wyżej w łańcuchu, nie jest już próbowany, choć później, inną drogą, dałby się udowodnić.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` `QUESTIONS`, `WHY` i `HOW` według sekcji „Twoja kolej”.

### Część B: implementacja

Zaimplementuj w `task.py` według pseudokodu:

- `backward_chain(rules, goal, ask)`: dowód celu (`Proof`) albo `None`;
- `explain(proof)`: linie wyjaśnienia „jak?”.

`ask(obserwacja, łańcuch)` zwraca `True` albo `False`. `Proof(fact, rule, premises)` pochodzi z `introai.logic.proof`; dla obserwacji `rule` jest `None`, a `premises` puste.

Kolejność pytań i łańcuchy są częścią zadania, bo od nich zależy „dlaczego?”. Testy porównują je więc z wersją kursu. Sprawdzają też, że:

- system nie pyta o fakty, które da się wywnioskować, i nie pyta dwa razy;
- cykl reguł się kończy;
- każdy krok dowodu używa reguły z bazy;
- na losowych bazach system dowodzi dokładnie tego, co wyprowadza wnioskowanie w przód;
- `explain` daje linie w podanym formacie.

`task.py` nie importuje `introai.logic.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/05_knowledge_and_logic/03_backward_chaining
```

Zacznij od `backward_chain`, potem `explain`, na końcu porozmawiaj z systemem przez `consult.py`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Udało Ci się przeprowadzić rozmowę z `consult.py` i zrozumieć odpowiedź na „why”.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Samej rozmowy w terminalu.** Logikę rozmowy sprawdzają testy pakietu; `consult.py` uruchamiasz sam.
- **Szybkości działania kodu.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego system ekspertowy jest kruchy.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.logic.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Ile pytań zadaje system dla różnych usterek, a ile obserwacji potrzebuje wnioskowanie w przód?
2. Jak różnią się diagnozy i wyjaśnienia przy tych samych objawach i innych odpowiedziach?
3. Co się dzieje, gdy jeden czujnik się myli?
4. Twoja kolej: nowa usterka i rozmowa z systemem w terminalu.

## Pytania kontrolne

1. Dlaczego wnioskowanie wstecz zadaje mniej pytań niż wnioskowanie w przód potrzebuje obserwacji? Kiedy lepsze jest wnioskowanie w przód?
2. Po co zapamiętywać odpowiedzi, skoro użytkownik i tak odpowie tak samo?
3. Cel, który jest już dowodzony wyżej w łańcuchu, nie udaje się. Dlaczego to nie psuje zupełności dla reguł Horna?
4. System z eksperymentu 3 jest równie pewny złej diagnozy jak dobrej. Co musiałby umieć, żeby było inaczej?
5. MYCIN był w pełni działający, a mimo to nie był rutynowo używany przy pacjentach. Jakie powody, poza jakością odpowiedzi, mogą o tym decydować?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: funkcja wewnętrzna</summary>

Najprościej napisać w `backward_chain` funkcję wewnętrzną `prove(fact, chain)`, która widzi `rules`, `ask` i słownik `answers` z odpowiedziami. `backward_chain` zwraca wtedy `prove(goal, [])`.

</details>

<details>
<summary>Podpowiedź 2: obserwacje</summary>

Zbiór `concluded = {rule.conclusion for rule in rules}`. Fakt spoza tego zbioru to obserwacja: jeśli nie ma go w `answers`, zapisz `answers[fact] = ask(fact, chain)`; potem zwróć `Proof(fact)` albo `None`.

</details>

<details>
<summary>Podpowiedź 3: reguła z wieloma przesłankami</summary>

Pętla `for premise in rule.premises:` z `break`, gdy `prove(premise, chain + [fact])` zwróci `None`. Konstrukcja `for … else` wykona `else` tylko wtedy, gdy pętla nie została przerwana, czyli gdy wszystkie przesłanki się udały.

</details>

## Co zapamiętać

- Wnioskowanie wstecz zaczyna od celu i schodzi do obserwacji; to przeszukiwanie w głąb drzewa AND-OR.
- System pyta tylko o obserwacje potrzebne na badanej drodze, pamięta odpowiedzi i przerywa cykle.
- Dowód daje wyjaśnienie „jak?”, a łańcuch celów wyjaśnienie „dlaczego?”.
- System ekspertowy to reguły, wnioskowanie i rozmowa; MYCIN pokazał siłę tego podejścia w latach 70.
- Podejście symboliczne jest kruche, kosztowne w budowie i nie wyraża niepewności. Moduły 6 i 7 odpowiadają na te ograniczenia.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/05_knowledge_and_logic/03_backward_chaining/](../../../solutions/05_knowledge_and_logic/03_backward_chaining/).
- To ostatnia lekcja core modułu 5. Lekcje opcjonalne to [5.4 Rezolucja](../04_resolution/README.pl.md) i [5.5 Wprowadzenie do logiki pierwszego rzędu](../05_first_order_logic/README.pl.md).
- [Moduł 6](../../06_uncertainty/README.pl.md) wraca do tych samych usterek robota, tym razem z prawdopodobieństwami zamiast pewności.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 7.5.4 (wnioskowanie w przód i wstecz).
- E. H. Shortliffe, *Computer-Based Medical Consultations: MYCIN*, Elsevier, 1976.
- B. G. Buchanan, E. H. Shortliffe (red.), *Rule-Based Expert Systems: The MYCIN Experiments of the Stanford Heuristic Programming Project*, Addison-Wesley, 1984.
