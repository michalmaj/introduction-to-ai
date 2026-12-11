[English](README.md) | **Polski**

# Lekcja 3.7 — Expectimax: gry z losowością

**Opcjonalna** · Wymagania: 3.3 Funkcje oceny i ograniczona głębokość (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- dodasz do drzewa gry węzły losowe i policzysz ręcznie ich wartość oczekiwaną;
- zaimplementujesz expectiminimax z tablicą transpozycji i rozwiążesz nim całe kółko i krzyżyk z poślizgiem;
- wyjaśnisz, dlaczego w grze z losowością liczy się skala wartości, a nie tylko ich kolejność;
- potraktujesz losowego przeciwnika jak węzeł losowy i ocenisz, co na tym zyskujesz, a czym ryzykujesz.

## Problem

Minimaks z lekcji 3.1 zakłada, że skutek ruchu jest pewny: kto stawia krzyżyk w rogu, ten ma krzyżyk w rogu. W wielu grach tak nie jest. W tryktraku o ruchu decydują kości, w brydżu rozdanie kart, a robot w magazynie, który chwyta paczkę, czasem ją upuszcza. Gracz dalej wybiera ruch, ale to, co z niego wyniknie, zależy częściowo od losu.

W tej lekcji grą z losowością jest **kółko i krzyżyk z poślizgiem**. Gracz celuje w wybrane pole, ale z prawdopodobieństwem *p* jego znak ześlizguje się na inne wolne pole, wylosowane spośród pozostałych. Przy *p* = 0 to zwykłe kółko i krzyżyk: przy dobrej grze obu stron kończy się remisem, a każde z dziewięciu otwarć jest tak samo dobre. Ile jest warta ta gra przy *p* = 0,2 i od którego pola warto ją zacząć?

## Intuicja

Przeciwnik w minimaksie zawsze wybiera odpowiedź najgorszą dla nas. Los tak nie działa: nie chce nam ani zaszkodzić, ani pomóc, po prostu losuje. Zakładanie najgorszego wyniku losowania byłoby więc przesadną ostrożnością. Rozsądniej policzyć, ile ruch daje średnio, biorąc każdy możliwy wynik z wagą równą jego prawdopodobieństwu. To wartość oczekiwana, którą znasz ze statystyki.

Drzewo gry dostaje więc trzeci rodzaj węzłów. Oprócz węzłów MAX i MIN pojawiają się **węzły losowe** (*chance nodes*). Nikt w nich nie wybiera ruchu: to los rozstrzyga, co stanie się dalej.

## Model formalny i pseudokod

### Węzły losowe

Gra z losowością ma te same elementy co gra z lekcji 3.1. W węźle losowym działają one tak:

- `to_move(s)` zwraca stałą `CHANCE` z `introai.games`;
- `actions(s)` wymienia możliwe wyniki losowania *r*, na przykład pola, na które może spaść znak;
- `result(s, r)` to stan po wyniku *r*;
- nowa metoda `probability(s, r)` podaje prawdopodobieństwo P(*r*). Prawdopodobieństwa wyników jednego węzła sumują się do 1.

Węzeł losowy nigdy nie jest stanem końcowym, bo los musi jeszcze rozstrzygnąć, co się stanie.

### Wartość expectiminimax

Wartość stanu z perspektywy gracza MAX zapisuje się tak:

$$
\text{EXPECTIMINIMAX}(s) =
\begin{cases}
\text{UTILITY}(s, \text{MAX}) & \text{gdy } s \text{ jest stanem końcowym,} \\
\max_{a} \text{EXPECTIMINIMAX}(\text{RESULT}(s, a)) & \text{gdy ruch ma MAX,} \\
\min_{a} \text{EXPECTIMINIMAX}(\text{RESULT}(s, a)) & \text{gdy ruch ma MIN,} \\
\sum_{r} P(r) \cdot \text{EXPECTIMINIMAX}(\text{RESULT}(s, r)) & \text{gdy decyduje los.}
\end{cases}
$$

Pierwsze trzy przypadki to minimaks z lekcji 3.1. Czwarty jest nowy: węzeł losowy jest wart sumy wartości swoich wyników, każdej pomnożonej przez jej prawdopodobieństwo. Russell i Norvig nazywają tę wartość expectiminimax. W grach bez przeciwnika, w których zostają tylko węzły MAX i węzły losowe, mówi się o expectimaksie. W praktyce obu nazw używa się zamiennie, a tytuł lekcji używa krótszej.

### Pseudokod

Tak jak w lekcji 3.1 wartość liczymy dla gracza, który ma ruch w stanie początkowym:

```text
EXPECTIMINIMAX-SEARCH(game, state):
    player ← game.to_move(state)
    zwróć VALUE(state)

VALUE(s):
    jeśli game.is_terminal(s): zwróć (game.utility(s, player), brak ruchu)
    jeśli game.to_move(s) = CHANCE:
        v ← suma po r z game.actions(s) iloczynów game.probability(s, r) · wartość VALUE(game.result(s, r))
        zwróć (v, brak ruchu)
    dla każdego ruchu a z game.actions(s) policz wartość VALUE(game.result(s, a))
    jeśli game.to_move(s) = player: zwróć największą z tych wartości i jej ruch
    w przeciwnym razie: zwróć najmniejszą z nich i jej ruch
```

Stan początkowy jest zawsze stanem, w którym wybiera gracz. W węźle losowym nie ma ruchu do wybrania.

### Kółko i krzyżyk z poślizgiem

Gra `SLIPPERY_TIC_TAC_TOE` z `introai.games` to kółko i krzyżyk z poślizgiem przy *p* = 0,2. Klasa `SlipperyKInARow` pozwala ustawić inne *p*. Jeden ruch przebiega w dwóch krokach:

1. **Gracz celuje.** Wybiera wolne pole, tak jak w zwykłej grze. Powstaje stan losowy, czyli „znak w locie”: ta sama plansza z wycelowanym znakiem zapisanym małą literą. Gdy O celuje w środek planszy `X.. / ... / ...`, stan to `("X..", ".o.", "...")`.
2. **Los decyduje, gdzie znak spadnie.** Z prawdopodobieństwem 1 − *p* znak trafia w wybrane pole, a z prawdopodobieństwem *p* ześlizguje się na jedno z pozostałych wolnych pól, każde tak samo prawdopodobne. Gdy wolne zostało już tylko wybrane pole, znak spada tam na pewno.

Przykład: X ma ruch w pozycji `X.. / .O. / ...` i celuje w prawy dolny róg. Wolnych pól jest siedem, więc znak trafi w róg z prawdopodobieństwem 0,8, a na każde z sześciu pozostałych pól z prawdopodobieństwem 0,2 / 6 ≈ 0,033:

```python
from introai.games import SLIPPERY_TIC_TAC_TOE as game

air = game.result(("X..", ".O.", "..."), (2, 2))  # ("X..", ".O.", "..x")
game.to_move(air)  # "CHANCE"
game.probability(air, (2, 2))  # 0.8
game.probability(air, (0, 1))  # 0.0333...
game.result(air, (0, 1))  # ("XX.", ".O.", "...")
```

Ruch jest wciąż parą `(wiersz, kolumna)`, a wynik losowania to pole, na które spadł znak.

### Koszt i tablica transpozycji

Losowość mnoży drzewo. Po każdym ruchu gracza przychodzi węzeł losowy, w którym znak może spaść na każde wolne pole. Przy *k* wolnych polach gracz ma *k* ruchów, a każdy z nich daje do *k* wyników losowania. Drzewo ma więc rzędu (*k*!)² liści, a nie *k*! jak w zwykłej grze. Weźmy pozycję `.X. / .O. / .X.`, w której ruch ma O i wolnych jest sześć pól. Minimaks wywołuje w niej `result` 1 108 razy, a expectiminimax w grze z poślizgiem 934 962 razy. Od pustej planszy takie przeszukiwanie nie skończyłoby się w rozsądnym czasie.

Pomaga to samo co w lekcji 3.1: **pozycje się powtarzają**. Tę samą planszę daje wiele kolejności ruchów, a w tej grze także różne wyniki losowania. Tablica transpozycji, czyli słownik z wartościami pozycji już policzonych, sprawia, że każdą pozycję liczy się tylko raz. Z nią ta sama pozycja kosztuje 1 798 wywołań `result`. Cała gra od pustej planszy ma 21 645 różnych stanów, decyzyjnych i losowych, a przeszukiwanie z tablicą wywołuje `result` 81 918 razy i kończy się w ułamku sekundy.

Tablica musi powstawać od nowa przy każdym wywołaniu przeszukiwania. Zapisane w niej wartości dotyczą jednej gry, z jednym *p*, i jednego gracza: tego, który ma ruch w stanie początkowym. Słownik wspólny dla wielu wywołań poda w nowym przeszukiwaniu wartości z innej gry albo liczone dla przeciwnika.

### Skala wartości ma znaczenie

Minimaks porównuje wartości tylko ze sobą: sprawdza, która jest większa. Jeśli zmienimy wartości liści tak, że ich kolejność zostanie ta sama, na przykład wyciągniemy pierwiastek z każdej dodatniej wartości, minimaks wybierze te same ruchy.

Expectimax liczy średnie, a w średniej liczą się też odległości między wartościami. Weźmy dwa węzły losowe P i Q, każdy z dwoma wynikami o prawdopodobieństwie 1/2:

| Węzeł | Wyniki | Wartość oczekiwana | Wyniki po pierwiastkowaniu | Wartość oczekiwana |
|---|---|---|---|---|
| P | 1 i 9 | 5 | 1 i 3 | 2 |
| Q | 4 i 5 | 4,5 | 2 i ≈ 2,24 | ≈ 2,12 |

Przed pierwiastkowaniem MAX wybiera P, a po nim Q, choć kolejność wyników się nie zmieniła. Pewność, że expectimax wybierze te same ruchy, daje tylko zmiana liniowa i rosnąca, czyli zamiana każdej wartości *x* na *a*·*x* + *b* z *a* > 0.

To ważna uwaga do lekcji 3.3. W grze z losowością funkcja oceny nie może tylko porządkować pozycji od gorszej do lepszej. Musi być proporcjonalna do wartości oczekiwanej pozycji, na przykład do szansy wygranej. Ocena ściśnięta wzorem *x* / (1 + |*x*|) zachowuje kolejność i w minimaksie działa dobrze, ale zmienia proporcje, więc w expectimaksie może prowadzić do innych ruchów.

### Losowy przeciwnik to też węzeł losowy

Węzłem losowym może być również przeciwnik, który gra losowo. `AgainstRandom(TIC_TAC_TOE, "X")` z `introai.games` to zwykłe kółko i krzyżyk widziane oczami kółka, które wie, że X wybiera ruchy na ślepo, każdy z tym samym prawdopodobieństwem. Ruchy X stają się wtedy wynikami losowania.

Minimaks gra z każdym tak, jakby miał przed sobą najlepszego możliwego przeciwnika. Z losowym X nigdy nie przegrywa, ale wygrywa rzadziej, niż mógłby. Expectimax zakłada losowego przeciwnika i chętnie gra ruchy, które dają dużą szansę wygranej, choć dobry przeciwnik by je ukarał. W 1000 partiach kółkiem z losowym X (ziarna 0–999) expectimax wygrał 937 razy, zremisował 57 i przegrał 6, a minimaks wygrał 822 razy i zremisował 178. Ten zysk jest wart tyle, ile założenie o przeciwniku. Z kimś, kto gra dobrze, ryzykowne ruchy expectimaksu mogą przegrywać.

### Ograniczenia

- **Przycinanie prawie nie działa.** Alfa-beta odcina gałąź, gdy wie, że jej wartość nie przekroczy granicy. Wartość węzła losowego zależy od wszystkich jego wyników, więc dopóki nie zbada się każdego, nic pewnego o niej nie wiadomo. Przycinać da się tylko wtedy, gdy znane są granice użyteczności, na przykład od −1 do 1. Taką odmianę alfa-bety opisał Ballard i nazwał \*-minimax.
- **Trzeba znać prawdopodobieństwa.** Expectimax jest tak dobry jak jego model losu. Jeśli prawdziwe *p* wynosi 0,3, a przeszukiwanie zakłada 0,1, najlepsze ruchy mogą być inne.
- **Koszt rośnie z liczbą wyników.** Rzut dwiema kośćmi w tryktraku ma 21 różnych wyników, więc drzewo rośnie znacznie szybciej niż w kółku i krzyżyku. W takich grach przeszukuje się płytko, a pozycje na granicy ocenia funkcją oceny, jak w lekcji 3.3.

## Prześledź ręcznie

### Przykład rozwiązany

MAX wybiera między dwoma węzłami losowymi, narysowanymi jako koła. W każdym z nich los rozstrzyga, do którego węzła MIN trafi gra, a MIN wybiera potem jeden z dwóch liści. Liczby przy krawędziach wychodzących z węzłów losowych to prawdopodobieństwa, a wartości liści są z perspektywy MAX:

<!-- generated:game-tree example=worked_chance_tree lang=pl -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    B -->|0,5| D["▼ D"]
    B -->|0,5| E["▼ E"]
    C -->|0,25| F["▼ F"]
    C -->|0,75| G["▼ G"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F --> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G --> G2(["G2: 4"])
```
<!-- /generated -->

Liczymy od liści do korzenia:

1. **Węzły MIN** biorą najmniejszą wartość: D = min(2, 4) = 2, E = min(7, 3) = 3, F = min(1, 6) = 1, G = min(5, 4) = 4.
2. **Węzły losowe** biorą wartość oczekiwaną: B = 0,5 · 2 + 0,5 · 3 = 2,5, a C = 0,25 · 1 + 0,75 · 4 = 3,25.
3. **MAX** wybiera większą z nich: A = max(2,5; 3,25) = 3,25, więc ruch do C.

<!-- generated:game-tree example=worked_chance_tree values=expectiminimax lang=pl -->
```mermaid
graph TD
    A["▲ A = 3,25"] --> B(("B = 2,5"))
    A ==> C(("C = 3,25"))
    B -->|0,5| D["▼ D = 2"]
    B -->|0,5| E["▼ E = 3"]
    C -->|0,25| F["▼ F = 1"]
    C -->|0,75| G["▼ G = 4"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F ==> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G ==> G2(["G2: 4"])
```
<!-- /generated -->

Grube krawędzie to wybory graczy, do których może dojść przy najlepszej grze. Pod węzłem losowym wszystkie krawędzie są cienkie, bo los niczego nie wybiera.

Gdyby traktować los jak przeciwnika, węzeł losowy dostawałby najgorszy wynik: B = min(2, 3) = 2, a C = min(1, 4) = 1. MAX wybrałby wtedy B, bo w najgorszym razie dostaje tam więcej. Expectimax wybiera C: zdarza się tam wprawdzie wynik gorszy, ale tylko z prawdopodobieństwem 0,25, a w pozostałych przypadkach MAX dostaje 4.

### Twoja kolej

**Drzewo 1.** Policz wartości expectiminimax wszystkich węzłów wewnętrznych: najpierw węzłów MIN od E do J, potem węzłów losowych B, C i D, a na końcu korzenia A.

<!-- generated:game-tree example=expectimax_exercise lang=pl -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    A --> D(("D"))
    B -->|0,5| E["▼ E"]
    B -->|0,5| F["▼ F"]
    C -->|0,2| G["▼ G"]
    C -->|0,8| H["▼ H"]
    D -->|0,7| I["▼ I"]
    D -->|0,3| J["▼ J"]
    E --> E1(["E1: 3"])
    E --> E2(["E2: 8"])
    F --> F1(["F1: 6"])
    F --> F2(["F2: 4"])
    G --> G1(["G1: 9"])
    G --> G2(["G2: 1"])
    H --> H1(["H1: 5"])
    H --> H2(["H2: 7"])
    I --> I1(["I1: 2"])
    I --> I2(["I2: 6"])
    J --> J1(["J1: 8"])
    J --> J2(["J2: 9"])
```
<!-- /generated -->

Wpisz je w słownik `EXPECTIMINIMAX_VALUES` w części A pliku `task.py`, a ruch MAX w korzeniu w `BEST_MOVE`.

**Drzewo 2.** Policz, który ruch wybiera MAX w tym drzewie:

<!-- generated:game-tree example=scale_exercise lang=pl -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    B -->|0,5| B1(["B1: 2"])
    B -->|0,5| B2(["B2: 8"])
    C -->|0,5| C1(["C1: 5"])
    C -->|0,5| C2(["C2: 6"])
```
<!-- /generated -->

Następnie podnieś każdy liść do kwadratu (2 zamienia się w 4, 8 w 64 i tak dalej) i policz jeszcze raz. Ruch MAX w drzewie z kwadratami wpisz w `SQUARED_BEST_MOVE`. Pytanie kontrolne 2 wraca do tego, co tu zobaczysz.

## Własności

| | Expectiminimax |
|---|---|
| Czas | O(*b*<sup>*m*</sup> *n*<sup>*m*</sup>) bez tablicy transpozycji, gdzie *b* to liczba ruchów, *n* liczba wyników losowania, a *m* liczba ruchów do końca gry; z tablicą rośnie z liczbą różnych stanów |
| Pamięć | O(*m*) bez tablicy, z tablicą rośnie z liczbą różnych stanów |
| Optymalność | wybiera ruch o największej wartości oczekiwanej, o ile model losu jest prawdziwy |
| Przycinanie | w ogólnym przypadku żadne |

Kółko i krzyżyk z poślizgiem przy *p* = 0,2 jest warte dla X 0,3347: losowość daje przewagę temu, kto zaczyna. Najlepszym otwarciem jest środek (0,3347), róg jest wart 0,1654, a pole przy krawędzi 0,0974. W zwykłym kółku i krzyżyku minimaks nie odróżnia tych otwarć, bo wszystkie są warte 0. W notebooku sprawdzisz, jak te wartości zmieniają się wraz z *p*.

## Częste błędy

1. **Los jako przeciwnik.** Węzeł losowy dostaje najmniejszą wartość swoich wyników, tak jakby ruch miał w nim przeciwnik. Zdarza się to w kodzie typu `max if mover == player else min` bez osobnego przypadku `CHANCE`. Przeszukiwanie gra wtedy zbyt ostrożnie i omija ruchy, które średnio dają najwięcej.
2. **Zwykła średnia.** Węzeł losowy liczy średnią arytmetyczną wyników i pomija `game.probability`. W grze z poślizgiem trafienie w wybrane pole ma prawdopodobieństwo 0,8, a każdy poślizg dużo mniejsze, więc taka średnia mocno przecenia poślizgi.
3. **Zmiana gracza w węźle losowym.** Przeszukiwanie przekazuje w dół flagę „maksymalizuję” i odwraca ją na każdym poziomie drzewa, również na poziomie losowym. Po losowaniu wybiera wtedy znowu ten sam gracz, który celował. O tym, kto ma ruch, rozstrzyga `game.to_move(s)`, a nie parzystość głębokości.
4. **Brak tablicy transpozycji.** Przeszukiwanie jest poprawne i przechodzi testy na małych pozycjach, ale całej gry nie zdąży policzyć. Test `test_whole_game` przerywa je po 200 000 wywołań `result`.
5. **Tablica wspólna dla wielu wywołań.** Słownik leży poza funkcją, na poziomie modułu albo jako domyślna wartość argumentu, i przeżywa wywołanie. Następne przeszukiwanie, z innym *p* albo dla drugiego gracza, dostaje z niego stare, błędne wartości.
6. **Węzeł losowy na starcie.** Przeszukiwanie dostaje stan, w którym znak jest jeszcze w locie. Nikt tam nie wybiera ruchu, więc nie ma czego zwrócić. Wartość otwarcia, czyli stanu po wycelowaniu, to wartość oczekiwana wyników: suma P(*r*) razy wartość stanu po wyniku *r*. Po wylądowaniu znaku ruch ma przeciwnik, więc wartość, którą zwraca dla niego przeszukiwanie, trzeba wziąć z przeciwnym znakiem.

Testy lekcji wykrywają pięć pierwszych błędów. Szósty dotyczy tego, jak używasz przeszukiwania, i wraca w notebooku.

## Zadanie

### Część A: expectiminimax ręcznie

Wypełnij w `task.py` słownik `EXPECTIMINIMAX_VALUES` oraz stałe `BEST_MOVE` i `SQUARED_BEST_MOVE` dla drzew z sekcji „Twoja kolej”. Wartości mogą być ułamkami dziesiętnymi. Test przyjmuje je z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` funkcję `expectiminimax_search(game, state)`, która:

- korzysta tylko z `game.to_move`, `game.actions`, `game.result`, `game.is_terminal`, `game.utility` i `game.probability`;
- zwraca parę `(wartość, ruch)`: wartość oczekiwaną stanu `state` dla gracza, który ma w nim ruch, i ruch, który tę wartość daje; gdy gra już się skończyła, ruchem jest `None`;
- zawsze dostaje stan, w którym wybiera gracz, nigdy węzeł losowy;
- działa na drzewach z węzłami losowymi, w kółku i krzyżyku z poślizgiem i w zwykłym kółku i krzyżyku z losowym przeciwnikiem;
- ma tablicę transpozycji, tworzoną od nowa przy każdym wywołaniu.

Wartości są sumami iloczynów liczb zmiennoprzecinkowych, więc testy porównują je z dokładnością do 10<sup>−9</sup>. Przyjmują też każdy ruch, którego wartość jest tak blisko najlepszej.

`task.py` nie importuje `introai.games.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/03_games_and_csp/07_expectimax
```

Komunikaty błędów mówią, która własność jest złamana. Jeśli zawodzi tylko `test_whole_game`, przeszukiwanie liczy dobrze, ale brakuje mu tablicy transpozycji.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Wyboru spośród równych ruchów.** Każdy ruch z najlepszą wartością jest dobry, więc testy nie sprawdzają, który z równych wybierasz.
- **Węzła losowego na starcie.** Testy nigdy nie podają stanu ze znakiem w locie.
- **Czasu działania.** Test całej gry liczy wywołania `result`, a nie sekundy. Kod wolny, ale oszczędny, przejdzie.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego expectimax wybiera środek.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.games.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jak wartości otwarć w środku, w rogu i przy krawędzi zmieniają się wraz z *p* od 0 do 1?
2. W ilu pozycjach poślizg zmienia najlepszy ruch przy *p* = 0,1, 0,2 i 0,3?
3. Kółko z losowym X: ile partii na 1000 wygrywa, remisuje i przegrywa expectimax, a ile minimaks?

## Pytania kontrolne

1. W zwykłym kółku i krzyżyku minimaks uważa wszystkie dziewięć otwarć za równie dobre. Dlaczego expectimax przy *p* = 0,2 wybiera środek?
2. Porównaj ruchy expectimaksu w drzewie 2 z części A przed podniesieniem liści do kwadratu i po nim. Co stałoby się z ruchem minimaksu? Wyjaśnij różnicę.
3. Grając kółkiem z losowym X, expectimax wygrał 937 partii z 1000 i przegrał 6, a minimaks wygrał 822 i nie przegrał żadnej. Dlaczego expectimax wygrywa częściej, a mimo to czasem przegrywa?
4. Dlaczego tablica transpozycji pozwala policzyć całą grę z poślizgiem i dlaczego musi powstawać od nowa przy każdym wywołaniu?
5. Załóżmy, że znak może się ześlizgnąć tylko na pole sąsiednie. Co trzeba zmienić w grze, a co w Twoim `expectiminimax_search`?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: od czego zacząć</summary>

Weź swój `minimax_search` z lekcji 3.1. Ma on już przypadki stanu końcowego, ruchu gracza i ruchu przeciwnika. Dopisz czwarty: gdy `game.to_move(s) == CHANCE`, zsumuj `game.probability(s, r) * wartość(game.result(s, r))` po wszystkich `r` z `game.actions(s)` i zwróć tę sumę bez ruchu.

</details>

<details>
<summary>Podpowiedź 2: wartości wychodzą złe</summary>

Gracz, dla którego liczysz wartości, to `player = game.to_move(state)` ze stanu początkowego i nie zmienia się w trakcie przeszukiwania. W każdym węźle sprawdzaj `game.to_move(s)`: jeśli to `player`, bierz największą wartość, jeśli `CHANCE`, wartość oczekiwaną, a w przeciwnym razie najmniejszą. Nie zmieniaj gracza na podstawie głębokości.

</details>

<details>
<summary>Podpowiedź 3: zawodzi tylko test całej gry</summary>

Dodaj słownik `solved = {}` wewnątrz `expectiminimax_search`, przed funkcją pomocniczą. Na początku funkcji pomocniczej sprawdź, czy stan już jest w słowniku, a przed każdym `return` zapisz w nim wynik. Kluczem jest stan, bo w jednym wywołaniu gracz `player` się nie zmienia. Wzór znajdziesz w alternatywnym rozwiązaniu lekcji 3.1 z tablicą transpozycji.

</details>

## Co zapamiętać

- Węzeł losowy jest wart sumy wartości wyników ważonych ich prawdopodobieństwami. Los nie jest przeciwnikiem.
- Expectiminimax to minimaks z jednym przypadkiem więcej. O tym, kto ma ruch, zawsze rozstrzyga `to_move`.
- Losowość mnoży drzewo, a tablica transpozycji, tworzona od nowa w każdym wywołaniu, sprowadza koszt do liczby różnych pozycji.
- W expectimaksie liczy się skala wartości, nie tylko ich kolejność. Funkcja oceny musi być proporcjonalna do wartości oczekiwanej.
- O ruchach decyduje model losu, także model przeciwnika. Dobry model daje zysk, zły naraża na straty.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/03_games_and_csp/07_expectimax/](../../../solutions/03_games_and_csp/07_expectimax/).
- Lekcja 3.8 pokazuje inny sposób na duże gry: zamiast przeszukiwać całe drzewo, rozgrywa wiele losowych partii i z nich szacuje wartości ruchów. Prawdopodobieństwo wróci w module 6, a wartość oczekiwana decyzji w [module 8](../../08_reinforcement_learning/README.pl.md), przy uczeniu ze wzmocnieniem.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 5.5 (gry z elementem losowym).
- B. W. Ballard, *The \*-minimax search procedure for trees containing chance nodes*, Artificial Intelligence 21(3), 1983, s. 327–350.
