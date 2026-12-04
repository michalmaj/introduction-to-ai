[English](answers.md) | **Polski**

# Lekcja 5.3 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/05_knowledge_and_logic/03_backward_chaining/README.pl.md).

## Część A

```python
QUESTIONS = ["a", "b", "c"]
WHY = ["g", "d"]
HOW = ["g: from f", "  f: from c", "    c: observed"]
```

<!-- generated:bc-trace example=bc_exercise lang=pl -->
Reguły:

1. d ∧ e ⇒ g
2. f ⇒ g
3. a ∧ b ⇒ d
4. c ⇒ d
5. b ∧ h ⇒ e
6. c ⇒ f

Cel: g. Odpowiedzi użytkownika: a tak, b nie, c tak, h tak.

| Pytanie | Obserwacja | Łańcuch celów („dlaczego?”) | Odpowiedź |
|---|---|---|---|
| 1 | a | g → d | tak |
| 2 | b | g → d | nie |
| 3 | c | g → d | tak |

Cel g wynika z reguły 2. Dowód („jak?”):

```text
g: from f
  f: from c
    c: observed
```
<!-- /generated -->

Reguła 1 potrzebuje *d* i *e*. *d* najpierw próbuje reguły 3: *a* tak, *b* nie, więc reguła 3 zawodzi; potem reguły 4: *c* tak, więc *d* jest udowodnione. Pytanie o *c* pada przy dowodzeniu *d* dla celu *g*, stąd łańcuch [*g*, *d*]. Potem *e* wymaga reguły 5, czyli *b* i *h*. Odpowiedź o *b* jest już znana (nie), więc system nie pyta drugi raz i porzuca regułę przed *h*. O *h* nie pyta w ogóle. Reguła 1 zawodzi, a reguła 2 potrzebuje *f*; *f* wynika z *c*, którego odpowiedź też jest znana. Stąd dowód *g* przez regułę 2.

## Część B

Rozwiązanie wzorcowe odpowiada pseudokodowi z lekcji: funkcja wewnętrzna `prove(fact, chain)` ze słownikiem odpowiedzi i pętlą `for … else` po przesłankach; `explain` jest rekurencyjna i dodaje dwie spacje na każdy poziom.

Alternatywy:

- [explain_with_a_stack.py](alternatives/explain_with_a_stack.py) przechodzi dowód stosem zamiast rekurencji;
- [memo_in_a_closure.py](alternatives/memo_in_a_closure.py) zapamiętuje odpowiedzi w małej funkcji otaczającej `ask`.

## Pytania kontrolne

### 1. Mniej pytań

Wnioskowanie wstecz idzie od konkretnego celu i pyta tylko o obserwacje na drogach, które bada. Wnioskowanie w przód nie wie, które obserwacje będą potrzebne, więc musi znać wszystkie. W eksperymencie 1 system zadał od 3 do 7 pytań, a wnioskowanie w przód potrzebowałoby 17 obserwacji. Wnioskowanie w przód jest lepsze, gdy dane i tak przychodzą same (czujniki, logi), gdy chcemy wszystkich wniosków naraz (np. wszystkich alarmów) albo gdy wiele celów dzieli te same drogi.

Dobra odpowiedź zawiera:

- kierunek od celu a od danych;
- liczby z eksperymentu albo przykład;
- co najmniej jedną sytuację, w której lepsze jest wnioskowanie w przód.

### 2. Po co pamiętać odpowiedzi

Pytanie kosztuje: operator musi coś sprawdzić, czasem podejść do robota albo uruchomić test. Drugie pytanie o to samo marnuje jego czas i podważa zaufanie do systemu. Gdyby użytkownik odpowiedział inaczej za drugim razem, baza zawierałaby sprzeczne obserwacje. Zapamiętanie odpowiedzi to też oszczędność obliczeń: obserwacja potrzebna w wielu regułach jest ustalana raz.

Dobra odpowiedź zawiera koszt pytania dla człowieka i problem niespójnych odpowiedzi.

### 3. Cykle a zupełność

Jeśli cel ma dowód, ma też dowód, w którym żaden cel nie powtarza się na drodze od korzenia do liścia. Gdy w dowodzie celu *a* pojawia się niżej znowu *a*, można zastąpić całe poddrzewo górnego *a* poddrzewem dolnego, które dowodzi tego samego krócej. Obcięcie dróg z powtórzonym celem nie gubi więc żadnego dowodu. Testy sprawdzają to na losowych bazach: wnioskowanie wstecz dowodzi dokładnie tego, co wyprowadza wnioskowanie w przód.

Dobra odpowiedź zawiera argument o skracaniu dowodu (albo jego intuicję) i wniosek, że ochrona przed cyklami nie odbiera zupełności.

### 4. Pewność złej diagnozy

System musiałby wyrażać niepewność: jak bardzo ufa każdemu czujnikowi i jak często zdarza się każda usterka. Mając te liczby, mógłby policzyć prawdopodobieństwo każdej diagnozy, zauważyć, że jedna obserwacja zmienia wszystko, i poprosić o sprawdzenie kluczowego odczytu jeszcze raz. To prowadzi do modułu 6 (twierdzenie Bayesa i sieci bayesowskie).

Dobra odpowiedź zawiera niepewność obserwacji, prawdopodobieństwo diagnoz i możliwość ponownego sprawdzenia.

### 5. Dlaczego MYCIN nie był używany

Twórcy MYCIN wymieniają między innymi kwestie etyczne i prawne (kto odpowiada za błędną decyzję systemu) oraz trudność wpięcia systemu w codzienną pracę przy ówczesnej technice. Do tego dochodzą czas potrzebny na wprowadzenie danych i rozmowę, zaufanie lekarzy, potrzeba utrzymywania reguł w zgodzie z nową wiedzą medyczną. Jakość odpowiedzi to tylko jeden z warunków wdrożenia.

Dobra odpowiedź zawiera co najmniej dwa powody spoza jakości odpowiedzi, w tym odpowiedzialność.

## Pomiary z notebooka

Wersja wzorcowa, kolejność zaleceń jak w `DIAGNOSES`:

| Stan robota | Diagnoza | Pytania |
|---|---|---|
| zepsuta ładowarka | repair_charger | 4 |
| zużyta bateria | replace_battery | 3 |
| przeciążenie | reduce_load | 4 |
| brudny lidar | clean_lidar | 5 |
| usterka radia | replace_radio | 7 |
| sprawny robot | brak | 5 |
| wnioskowanie w przód | — | wszystkie 17 obserwacji |

Jedna błędna obserwacja (dioda ładowarki „świeci”, choć ładowarka jest zepsuta) zmienia diagnozę z repair_charger na replace_battery, z równie przekonującym wyjaśnieniem.
