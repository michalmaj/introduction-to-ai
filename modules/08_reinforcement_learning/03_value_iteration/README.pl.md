[English](README.md) | **Polski**

# Lekcja 8.3 — Iteracja wartości

**Opcjonalna** · Wymagania: 8.2 MDP i Q-learning (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- zapiszesz równanie optymalności Bellmana i policzysz ręcznie jedną aktualizację wartości pola;
- zaimplementujesz iterację wartości i wyznaczanie polityki z wartości dla dowolnego MDP o znanym modelu;
- wyjaśnisz, dlaczego iteracja wartości się zatrzymuje i od czego zależy liczba przebiegów;
- odtworzysz wartości i politykę świata 4 × 3 z podręcznika Russella i Norviga oraz pokażesz, jak polityka zmienia się z nagrodą za krok;
- porównasz planowanie z modelem z uczeniem bez modelu i ocenisz, co się dzieje, gdy model jest błędny.

## Problem

W lekcji 8.2 robot w śliskiej hali uczył się jeździć z samych nagród. Potrzebował tysięcy epizodów w symulatorze, zanim jego polityka przestała prowadzić do kałuż. Załóżmy teraz, że serwis zmierzył poślizg po myciu podłogi: robot jedzie w wybranym kierunku z prawdopodobieństwem 0,6, a w każdą ze stron zsuwa się z prawdopodobieństwem 0,2. Mapa kałuż też jest znana. Robot ma więc pełny model hali. Czy musi jeszcze jeździć, żeby nauczyć się najlepszej polityki?

Nie musi. Gdy model jest znany, najlepszą politykę da się policzyć, tak jak A* liczył trasę w module 2. Tym razem wynikiem nie jest jednak jedna trasa ze startu, tylko ruch dla każdego pola, i ten ruch uwzględnia poślizg.

## Intuicja

Wyobraź sobie, że przy każdym polu hali stoi tabliczka z liczbą: ile średnio kosztuje dojazd z tego pola do doku, gdy robot jeździ najlepiej, jak się da. Gdyby tabliczki były prawdziwe, wybór ruchu byłby prosty. Robot sprawdza, gdzie może wylądować po każdym ruchu, z jakim prawdopodobieństwem i za jaką nagrodę, i wybiera ruch o najlepszej średniej.

Tabliczek nikt jednak nie zna. Iteracja wartości zaczyna od zer na wszystkich tabliczkach i poprawia je według tej samej reguły: nowa liczba na tabliczce to najlepsza średnia z tego, co pokazują tabliczki pól, na które robot może trafić. Pola przy doku poznają prawdę od razu, bo dok jest jeden ruch dalej. Z każdym przebiegiem prawda dociera o jedno pole dalej, aż kolejny przebieg niczego już nie zmienia.

## Równanie optymalności Bellmana

Lekcja 8.2 opisała równaniem Bellmana najlepszą wartość akcji *Q*\*(*s*, *a*). Najlepsza **wartość stanu** *V*\*(*s*) to wartość najlepszej akcji w tym stanie:

$$V^*(s) = \max_a \sum_{s'} P(s' \mid s, a)\,\bigl[R(s, a, s') + \gamma\, V^*(s')\bigr].$$

To **równanie optymalności Bellmana**. Stan końcowy ma wartość 0. Gdy wynik ruchu kończy epizod (dok albo kałuża), w nawiasie zostaje sama nagroda. Suma pod maksimum to wartość akcji, którą w zadaniu liczy funkcja `action_value`:

$$Q(s, a) = \sum_{s'} P(s' \mid s, a)\,\bigl[R(s, a, s') + \gamma\, V(s')\bigr].$$

Policzenie nowej wartości *V*(*s*) z obecnych wartości sąsiednich pól to **aktualizacja Bellmana** (*Bellman backup*). Oto jedna aktualizacja w hali z poślizgiem 0,1:

<!-- generated:bellman-update example=bellman_worked lang=pl -->
Pole (2, 2) w hali z poślizgiem *p* = 0,1: robot jedzie w wybranym kierunku z prawdopodobieństwem 0,8, a z prawdopodobieństwem 0,1 zsuwa się w każdą z dwóch stron. Każdy ruch, także odbicie od ściany, to nagroda −1. Wjazd w kałużę to nagroda −50 i koniec epizodu. γ = 1.

Obecne wartości: N: −5, E: −3, S: ściana (robot zostaje w polu, którego obecna wartość to −6), W: −7.

*Q*(*s*, *a*) to suma po wynikach akcji: prawdopodobieństwo · (nagroda + γ · wartość następnego pola). Gdy wynik kończy epizod, zostaje samo prawdopodobieństwo · nagroda.

| Akcja | Wyniki: kierunek, prawdopodobieństwo · (nagroda + γ · wartość) | *Q*(*s*, *a*) |
|---|---|---|
| N | N: 0,8 · (−1 + (−5)); W: 0,1 · (−1 + (−7)); E: 0,1 · (−1 + (−3)) | −4,8 − 0,8 − 0,4 = −6 |
| E | E: 0,8 · (−1 + (−3)); N: 0,1 · (−1 + (−5)); S: 0,1 · (−1 + (−6)) | −3,2 − 0,6 − 0,7 = −4,5 |
| S | S: 0,8 · (−1 + (−6)); E: 0,1 · (−1 + (−3)); W: 0,1 · (−1 + (−7)) | −5,6 − 0,4 − 0,8 = −6,8 |
| W | W: 0,8 · (−1 + (−7)); S: 0,1 · (−1 + (−6)); N: 0,1 · (−1 + (−5)) | −6,4 − 0,7 − 0,6 = −7,7 |

Największe *Q* ma akcja E, więc nowa wartość pola to *V*(*s*) = max *Q*(*s*, ·) = −4,5.
<!-- /generated -->

Wygrywa ruch na wschód, który prowadzi do pola o najlepszej wartości. Poślizg na południe kończy się odbiciem od ściany, a to kosztuje tylko jeden ruch. W ćwiczeniu 1 po tym samym poślizgu robot ląduje w kałuży.

## Iteracja wartości

**Iteracja wartości** (Bellman, 1957) powtarza aktualizację Bellmana dla wszystkich stanów:

1. Na początku każdy stan ma wartość 0.
2. Jeden **przebieg** (*sweep*) liczy nową wartość każdego stanu niekońcowego jako największe *Q*(*s*, *a*) po wszystkich akcjach, a do liczenia używa wartości z poprzedniego przebiegu. Stany końcowe zostają przy 0.
3. Gdy w przebiegu żadna wartość nie zmieniła się o `tol` lub więcej, iteracja się kończy.

Na korytarzu bez poślizgu widać, jak wartości rozchodzą się od doku:

<!-- generated:sweep-table example=sweeps_worked lang=pl -->
Mapa (`R` to start, `D` dok, `~` strefa wolnej jazdy):

```text
######
#R.~D#
######
```

Bez poślizgu, γ = 1. Nagroda za ruch to minus jego koszt: wjazd w strefę wolnej jazdy kosztuje 3, każdy inny ruch i odbicie od ściany 1. Wszystkie wartości zaczynają od 0, a dok zawsze ma wartość 0. Jeden przebieg liczy nową wartość każdego pola z wartości z poprzedniego przebiegu.

| Przebieg | (1, 1) | (1, 2) | (1, 3) | Największa zmiana |
|---|---|---|---|---|
| 1 | −1 | −1 | −1 | 1 |
| 2 | −2 | −2 | −1 | 1 |
| 3 | −3 | −3 | −1 | 1 |
| 4 | −4 | −4 | −1 | 1 |
| 5 | −5 | −4 | −1 | 1 |
| 6 | −5 | −4 | −1 | 0 |

Przebieg 6 nie zmienia już żadnej wartości, więc iteracja kończy się po 6 przebiegach.
<!-- /generated -->

Po pierwszym przebiegu każde pole ma −1. Przy zerach dookoła każdy ruch kosztuje 1, a dalsza droga wydaje się darmowa. To znowu optymistyczne wartości początkowe z lekcji 8.1. Pole przy doku zna swoją prawdziwą wartość już po pierwszym przebiegu, pole dalej po kolejnych. Pole (1, 2) przez kilka przebiegów wygląda lepiej, niż jest naprawdę: odbijanie się od ściany wydaje się tanie, dopóki wartości dookoła są optymistyczne. Ostatecznie ma −4, bo jedyna droga do doku prowadzi przez strefę wolnej jazdy: 3 za wjazd w strefę i 1 za wjazd do doku. Wartość pola to więc minus czas najszybszego dojazdu, a nie minus liczba ruchów.

**Dlaczego iteracja się kończy?** Przy γ < 1 po jednej aktualizacji wszystkich stanów największy błąd wartości jest najwyżej γ razy taki jak przed nią. Mówimy, że aktualizacja Bellmana jest **odwzorowaniem zwężającym** (*contraction*). Po *k* przebiegach błąd jest więc najwyżej γ<sup>*k*</sup> razy początkowy i w końcu spada poniżej `tol`. Przy γ = 1 to rozumowanie nie działa. Iteracja może się wtedy w ogóle nie zatrzymać, np. gdy jazda w kółko daje dodatnią nagrodę. W hali się zatrzymuje, bo każda nagroda jest ujemna, a z każdego pola da się dojechać do doku. Krążenie bez końca ma wtedy wartość −∞, więc najlepsza polityka zawsze kończy epizod. Takie zadania nazywa się **stochastycznymi problemami najkrótszej ścieżki** (*stochastic shortest path*). Lekcja 8.4 pokazuje, co się dzieje, gdy nagroda tego warunku nie spełnia.

Liczba przebiegów zależy od odległości do doku i od poślizgu. W hali `strip` z lekcji 8.2, z tolerancją `tol` = 10<sup>−9</sup>:

| Poślizg | 0 | 0,05 | 0,1 | 0,2 |
|---|---|---|---|---|
| Przebiegi, γ = 1 | 12 | 40 | 57 | 116 |
| Przebiegi, γ = 0,9 | 12 | 36 | 48 | 79 |

Bez poślizgu wartość pola ustala się w przebiegu o numerze równym czasowi dojazdu z tego pola do doku. Przebiegów jest więc o jeden więcej, niż trwa najdłuższy dojazd: w hali `strip`, bez stref wolnej jazdy, to 11 ruchów i 12 przebiegów. Z poślizgiem robot może krążyć, a wartości zbliżają się do prawdziwych coraz wolniej, choć nigdy ich nie przeskakują. Przy γ = 0,9 dalekie nagrody ważą mniej, więc w hali z poślizgiem iteracja kończy się szybciej.

**Z poprzedniego przebiegu czy w miejscu?** W pseudokodzie przebieg liczy wszystkie nowe wartości z wartości poprzedniego przebiegu. Można też od razu nadpisywać wartości i w tym samym przebiegu korzystać z tych już policzonych. Taka odmiana zbiega do tych samych wartości, zwykle w mniejszej liczbie przebiegów: w hali `strip` przy poślizgu 0,2 i γ = 1 w 69 zamiast 116. Testy przyjmują obie.

## Polityka z wartości

Gdy wartości przestały się zmieniać, najlepsza polityka wybiera w każdym stanie akcję o największej wartości:

$$\pi^*(s) = \arg\max_a Q(s, a).$$

Wartości dwóch akcji, które w rzeczywistości są równe, mogą się różnić o 10<sup>−16</sup>, bo sumy z poślizgiem są liczone z zaokrągleniami. Dlatego `extract_policy` uznaje za równe wartości bliższe niż `TIE` = 10<sup>−9</sup>. Remis rozstrzyga kolejność akcji w `mdp.actions`, w hali N, E, S, W.

Najlepsza akcja nie musi wskazywać sąsiada o najlepszej wartości. Wartość akcji liczy też poślizg. W śliskiej hali przy kałużach ruch prosto w stronę najlepszego pola może kosztować więcej niż ruch, po którym poślizg nie grozi zwarciem.

## Świat 4 × 3

Russell i Norvig pokazują iterację wartości na małym świecie 4 × 3. Pola mają współrzędne (*x*, *y*) liczone od lewego dolnego rogu, a agent startuje w polu (1, 1). Pole (2, 2) to ściana. Wjazd do pola (4, 3) daje nagrodę +1, a do pola (4, 2) nagrodę −1, i oba kończą epizod. Każdy ruch daje nagrodę −0,04. Agent jedzie w wybranym kierunku z prawdopodobieństwem 0,8, a w każdą ze stron prostopadłych z prawdopodobieństwem 0,1, tak jak robot w hali przy poślizgu 0,1. W pakiecie ten świat to `aima_world()`, a `aima_cell(x, y)` zamienia pole (*x*, *y*) z książki na (wiersz, kolumna) liczone od góry.

Wartości po iteracji wartości (γ = 1, 37 przebiegów) i polityka:

| | *x* = 1 | *x* = 2 | *x* = 3 | *x* = 4 |
|---|---|---|---|---|
| *y* = 3 | 0,812 → | 0,868 → | 0,918 → | +1 |
| *y* = 2 | 0,762 ↑ | ściana | 0,660 ↑ | −1 |
| *y* = 1 | 0,705 ↑ | 0,655 ← | 0,611 ← | 0,388 ← |

W 4. wydaniu książki (rys. 17.3) wartości są o 0,04 wyższe, np. 0,8516 zamiast 0,812 w polu (1, 3). Książka liczy −0,04 tylko za ruch na pole, które nie kończy epizodu, więc ostatni ruch, do wyjścia, daje samo +1 albo −1. U nas −0,04 kosztuje każdy ruch, także ten ostatni. Przy γ = 1 każdy przejazd kończy się dokładnie jednym wjazdem do wyjścia, więc różnica wynosi 0,04 w każdym polu. Wartości wszystkich akcji w danym polu przesuwają się o tyle samo, więc wybór akcji się nie zmienia. Druga różnica: w książce stany końcowe mają wartości +1 i −1, a tu +1 i −1 to nagrody za wjazd, a stany końcowe mają wartość 0.

Ciekawe są pola (3, 1) i (4, 1). Agent jedzie z nich w lewo, naokoło. Z pola (4, 1) ruch w górę prowadzi prosto w pole −1, a z pola (3, 1) na pole obok niego, skąd poślizg mógłby agenta zepchnąć w −1. Ostrożność kosztuje kilka ruchów po −0,04, a poślizg w pole −1 znacznie więcej.

Polityka zależy od nagrody za krok:

- przy −0,04 agent jedzie ostrożnie naokoło;
- przy −0,4 każdy ruch jest na tyle drogi, że agent jedzie skrótem obok pola −1. W dolnym wierszu jedzie ↑ → ↑ ←, a pole (1, 1) ma wartość −1,6;
- przy −2 każdy ruch jest tak drogi, że agent z pola (3, 2) wjeżdża prosto w pole −1. Szybki koniec za −1 jest lepszy niż każda dłuższa droga do +1.

Agent przy nagrodzie −2 nie robi niczego głupiego. Maksymalizuje dokładnie to, co mu policzono. Lekcja 8.4 wraca do tego, jak dobierać nagrody.

## Planowanie a uczenie

| | Iteracja wartości | Q-learning (8.2) | A* (moduł 2) |
|---|---|---|---|
| Co musi wiedzieć | cały model: wyniki każdej akcji z prawdopodobieństwami i nagrodami | nic, uczy się z nagród za własne przejazdy | mapę i koszty, w świecie bez poślizgu |
| Co daje | wartości i politykę dla każdego stanu | tabelę *Q* i politykę dla odwiedzanych stanów | jedną trasę z jednego startu |
| Koszt | przebiegi po wszystkich stanach, bez jeżdżenia | tysiące epizodów | rozwinięte węzły |
| Gdy model jest błędny | polityka najlepsza dla błędnego modelu | nie dotyczy | trasa dla błędnego modelu |

A* to szczególny przypadek planowania: świat jest deterministyczny, start jest jeden, a heurystyka pozwala pominąć pola, które nie leżą na dobrej drodze. Iteracja wartości liczy wartości wszystkich pól, bo przy poślizgu robot może trafić wszędzie. W hali bez poślizgu wartość każdego pola to minus czas najszybszego dojazdu do doku, czyli to, co policzyłoby przeszukiwanie kosztowe z lekcji 2.3 uruchomione z każdego pola osobno.

**Iteracja polityki** (Howard, 1960) to druga klasyczna metoda planowania w MDP. Zaczyna od dowolnej polityki i dokładnie oblicza jej wartości. Potem w każdym stanie wybiera akcję najlepszą względem tych wartości i powtarza obie czynności, aż polityka przestanie się zmieniać. Zwykle wystarcza kilka takich kroków. W tym kursie tylko ją wspominamy.

## Ograniczenia

- **Model musi być znany i prawdziwy.** Iteracja wartości daje politykę najlepszą dla modelu, który dostała. W hali `strip` z prawdziwym poślizgiem 0,2 robot planuje z różnymi założonymi poślizgami:

  | Założony poślizg | Plan obiecuje koszt | Naprawdę kosztuje |
  |---|---|---|
  | 0 | 9,00 | 41,85 |
  | 0,02 | 11,77 | 25,23 |
  | 0,05 | 13,03 | 22,19 |
  | 0,1 | 15,32 | 22,19 |
  | 0,2 | 22,19 | 22,19 |

  Lekko błędny model daje dobrą politykę, ale fałszywą obietnicę. Bardzo błędny model daje złą politykę. Eksperyment 4 pozwala to sprawdzić.
- **Liczba stanów.** Każdy przebieg odwiedza każdy stan i każdą akcję. Hala `strip` ma 30 stanów, świat paczek z lekcji 8.2 tysiące, a prawdziwe zadania miliardy. Wtedy wartości przybliża się funkcją, np. siecią neuronową, i aktualizuje tylko stany, przez które agent rzeczywiście przejeżdża.
- **Skąd wziąć model?** Gdy modelu nie ma, można go oszacować z danych. Robot jeździ w symulatorze, zlicza, jak często ruch z pola *s* kończy się w polu *s*′, a potem planuje z tym oszacowaniem. Tak działa uczenie ze wzmocnieniem z modelem (*model-based*). Każdy błąd oszacowania prowadzi jednak do problemu z tabeli wyżej.

## Pseudokod

```text
function ACTION-VALUE(mdp, V, s, a, γ) returns a number
    q ← 0
    for each outcome (p, s′, r, done) in mdp.OUTCOMES(s, a)
        if done then q ← q + p × r                         ▷ nothing follows the end
        else q ← q + p × (r + γ × V[s′])
    return q

function VALUE-ITERATION(mdp, γ, tol) returns V, sweeps
    V[s] ← 0 for every state s in mdp.states; sweeps ← 0
    repeat
        sweeps ← sweeps + 1
        for each state s in mdp.states
            if mdp.IS-TERMINAL(s) then V′[s] ← 0
            else V′[s] ← max over a in mdp.actions of ACTION-VALUE(mdp, V, s, a, γ)
        change ← max over states s of |V′[s] − V[s]|
        V ← V′                                              ▷ the next sweep starts from V′
    until change < tol
    return V, sweeps

function EXTRACT-POLICY(mdp, V, γ) returns a policy
    for each state s in mdp.states that is not terminal
        π[s] ← the action a in mdp.actions with the largest ACTION-VALUE(mdp, V, s, a, γ)
                      ▷ values closer than TIE are equal; a tie: the first in mdp.actions
    return π
```

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: jedna aktualizacja Bellmana i przebiegi na korytarzu ze strefą wolnej jazdy.

### Twoja kolej

**1. Aktualizacja przy kałuży.** Pole w innej hali, z innymi wartościami sąsiadów. Na południu zamiast ściany jest kałuża:

<!-- generated:bellman-update example=bellman_exercise lang=pl show=inputs -->
Pole (2, 2) w hali z poślizgiem *p* = 0,1: robot jedzie w wybranym kierunku z prawdopodobieństwem 0,8, a z prawdopodobieństwem 0,1 zsuwa się w każdą z dwóch stron. Każdy ruch, także odbicie od ściany, to nagroda −1. Wjazd w kałużę to nagroda −50 i koniec epizodu. γ = 1.

Obecne wartości: N: −4, E: −2, S: kałuża, W: −6.
<!-- /generated -->

**2. Przebiegi na korytarzu.**

<!-- generated:sweep-table example=sweeps_exercise lang=pl show=inputs -->
Mapa (`R` to start, `D` dok, `~` strefa wolnej jazdy):

```text
#######
#R..~D#
#######
```

Bez poślizgu, γ = 1. Nagroda za ruch to minus jego koszt: wjazd w strefę wolnej jazdy kosztuje 3, każdy inny ruch i odbicie od ściany 1. Wszystkie wartości zaczynają od 0, a dok zawsze ma wartość 0. Jeden przebieg liczy nową wartość każdego pola z wartości z poprzedniego przebiegu.
<!-- /generated -->

Wpisz w `task.py`:

- `Q_NORTH` i `Q_EAST`: *Q*(*s*, N) i *Q*(*s*, E) z punktu 1;
- `BEST_ACTION`: akcję o największym *Q* z punktu 1;
- `AFTER_SWEEP_5`: wartości czterech pól korytarza z punktu 2 po piątym przebiegu, od lewej, jako krotkę liczb;
- `SWEEPS`: liczbę przebiegów, po której iteracja wartości kończy się na tym korytarzu, razem z przebiegiem, który niczego już nie zmienia.

## Własności

| | Iteracja wartości |
|---|---|
| Czego potrzebuje | pełnego modelu: wyników każdej akcji z prawdopodobieństwami i nagrodami |
| Co daje | wartości wszystkich stanów i najlepszą politykę |
| Gwarancja | przy γ < 1 zbieżność do *V*\*; przy γ = 1 wtedy, gdy krążenie się nie opłaca i z każdego stanu da się dojść do końca |
| Koszt jednego przebiegu | stany × akcje × wyniki akcji |
| Liczba przebiegów | rośnie z odległością do celu, z poślizgiem i z γ |

## Częste błędy

1. **Najlepszy wynik zamiast średniej.** `action_value` bierze najlepszy z wyników akcji zamiast sumy ważonej prawdopodobieństwami. Robot planuje wtedy tak, jakby poślizg zawsze mu sprzyjał, i jeździ tuż przy kałużach.
2. **Przyszłość po końcu.** `action_value` dodaje γ · *V*(*s*′) także dla wyniku, który kończy epizod. Wartość zapisana dla doku czy kałuży nie powinna niczego zmieniać.
3. **Bez dyskontowania.** `action_value` pomija γ i przy γ < 1 liczy tak, jakby γ = 1.
4. **Wartość dla doku.** `value_iteration` aktualizuje także stany końcowe. Dok dostaje wtedy ujemną wartość, choć po dojeździe do doku nic już się nie dzieje.
5. **Jeden przebieg.** `value_iteration` kończy po pierwszym przebiegu, np. przez `return` wcięty o poziom za głęboko. Wartości wyglądają wtedy tak, jakby dalsza droga była darmowa.
6. **W stronę najlepszego sąsiada.** `extract_policy` wybiera ruch, który wskazuje pole o najlepszej wartości, i pomija poślizg. W śliskiej hali robot jeździ wtedy przy kałużach jak robot z A*.
7. **Remis dla ostatniej akcji.** `extract_policy` przy równych wartościach wybiera ostatnią z równych akcji, a nie pierwszą w `mdp.actions`.
8. **γ zgubione przy wyborze akcji.** `extract_policy` liczy wartości akcji z γ = 1 zamiast z podanego `gamma`. Przy γ < 1 może wtedy wybrać akcję, która opłaca się tylko bez dyskontowania.
9. **Suma zmian zamiast największej.** `value_iteration` kończy, gdy suma zmian wszystkich wartości spadnie poniżej `tol`, a nie największa zmiana. Iteracja trwa wtedy dłużej, niż mówi reguła, i tym dłużej, im więcej stanów ma MDP.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Testy porównują akcję i liczbę przebiegów dokładnie, a liczby z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `action_value(mdp, values, state, action, gamma)`: *Q*(*state*, *action*) policzone z wartości `values`;
- `value_iteration(mdp, gamma=1.0, tol=1e-9)`: para (słownik wartości wszystkich stanów, liczba przebiegów);
- `extract_policy(mdp, values, gamma=1.0)`: słownik {stan: akcja} dla każdego stanu, który nie jest końcowy.

MDP ma listę stanów `mdp.states` (razem ze stanami końcowymi), krotkę akcji `mdp.actions` i dwie metody. `mdp.outcomes(state, action)` zwraca listę wyników akcji z polami `probability`, `next_state`, `reward` i `done`, a `mdp.is_terminal(state)` mówi, czy stan jest końcowy. Taki interfejs mają śliska hala z lekcji 8.2 i świat 4 × 3. Słownik `values` ma wpis dla każdego stanu z `mdp.states`. Następny stan wyniku z `done = True` może go nie mieć, bo kałuża nie jest stanem hali. Żadna funkcja nie zmienia słownika `values`, który dostaje.

Testy sprawdzają:

- `action_value`: liczby z przykładu rozwiązanego, wynik pewny, γ, średnią z wynikiem kończącym epizod i wartości w śliskiej hali przy poślizgu 0,2, a także to, że wynik kończący epizod pomija wartość zapisaną dla stanu końcowego;
- `value_iteration`: wartości i liczbę przebiegów na korytarzu z dokiem po lewej stronie; wartości w hali `strip` bez poślizgu i z poślizgiem 0,2 przy γ = 1 i γ = 0,9 w porównaniu z planowaniem z pakietu; wartości świata 4 × 3 w porównaniu z liczbami z książki; wartość 0 stanów końcowych; warunek stopu: przy `tol` = 0,5 iteracja kończy się wcześniej, a jeszcze jeden przebieg zmienia wartości o mniej niż `tol`, a w MDP z dwoma niezależnymi stanami liczba przebiegów zgadza się z regułą największej zmiany;
- `extract_policy`: w hali `strip` przy poślizgu 0,1 i 0,2 polityka ma z każdego pola oczekiwany koszt najlepszej polityki; polityka świata 4 × 3 przy nagrodzie za krok −0,04 i −2; γ = 0,9 w hali `strip` i w małym przykładzie, w którym γ zmienia najlepszą akcję; remisy w dwóch kolejnościach akcji, także przy wartościach różniących się o mniej niż `TIE`;
- to, że funkcje nie zmieniają słownika `values`.

`task.py` nie importuje `introai.reinforcement.planning` ani modułów `reference` z pakietu.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/08_reinforcement_learning/03_value_iteration
```

Zacznij od `action_value`, a potem napisz `value_iteration` i `extract_policy`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz uzasadnić wybór akcji w ćwiczeniu 1.
- Potrafisz wyjaśnić, kiedy lepiej planować iteracją wartości, a kiedy uczyć się Q-learningiem.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Liczby przebiegów w hali z poślizgiem.** Odmiana, która nadpisuje wartości w trakcie przebiegu, potrzebuje zwykle mniej przebiegów. Testy porównują liczbę przebiegów tylko tam, gdzie obie odmiany dają tę samą: na korytarzu bez poślizgu i w małym MDP, w którym stany od siebie nie zależą.
- **Polityki strzałka po strzałce w hali.** W hali kilka polityk może mieć ten sam koszt. Testy porównują oczekiwany koszt polityki, a strzałki tylko tam, gdzie najlepsza akcja jest jedna: w świecie 4 × 3 i w małych przykładach.
- **Szybkości.** Testy nie mierzą czasu. Ile trwa przebieg i ile ich trzeba, badasz w eksperymencie 2.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wartości rozchodzą się od doku albo co zakłada model.
- **Obejścia zakazu importu.** Test wykrywa zwykły import planowania z pakietu, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Świat 4 × 3: Twoje wartości a liczby z tabeli w tej lekcji i polityki przy trzech nagrodach za krok.
2. Liczba przebiegów i czas w zależności od poślizgu i γ w hali `strip`.
3. Ta sama polityka co z Q-learningu: Twoja iteracja wartości w milisekundach a Q-learning z pakietu po 300 i po 2000 epizodów, porównane pole po polu.
4. Planowanie z błędnym modelem poślizgu.
5. Twoja kolej: inny poślizg albo inna nagroda za krok.

## Pytania kontrolne

1. W ćwiczeniu 1 ruch na wschód prowadzi do pola o najlepszej wartości. Która akcja okazała się najlepsza i dlaczego? Jak wynik zależy od poślizgu: przy jakim poślizgu wschód i północ byłyby równie dobre?
2. Na korytarzu bez poślizgu wartości rozchodzą się od doku o jedno pole na przebieg. Ile przebiegów potrzeba w hali bez poślizgu i bez stref wolnej jazdy, w której najdalsze pole jest 60 ruchów od doku? Co to oznacza dla bardzo dużej hali?
3. Iteracja wartości liczy najlepszą politykę w milisekundach, a Q-learning potrzebuje tysięcy epizodów. Kiedy mimo to lepiej wybrać Q-learning?
4. Przy założonym poślizgu 0,05 plan obiecuje koszt 13,03, a naprawdę kosztuje 22,19, tyle co plan z prawdziwym poślizgiem 0,2. Przy założonym poślizgu 0 kosztuje 41,85. Co z tego wynika dla robota, który dostał model hali od serwisu?
5. W świecie 4 × 3 przy nagrodzie za krok −2 agent z pola (3, 2) wjeżdża prosto w pole −1. Czy to błąd agenta? Co ten przykład mówi o wybieraniu nagród?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: action_value</summary>

Zacznij od `total = 0.0`. Dla każdego wyniku `o` z `mdp.outcomes(state, action)` dodaj `o.probability * o.reward`, a gdy `o.done` jest fałszywe, dodaj jeszcze `o.probability * gamma * values[o.next_state]`. Gdy `o.done` jest prawdziwe, nie zaglądaj do `values`.

</details>

<details>
<summary>Podpowiedź 2: value_iteration</summary>

Zacznij od `values = {s: 0.0 for s in mdp.states}` i `sweeps = 0`. W pętli `while True:` zwiększ `sweeps`, zbuduj nowy słownik `new`: stan końcowy dostaje 0.0, a pozostałe `max(action_value(mdp, values, s, a, gamma) for a in mdp.actions)`. Policz `change = max(abs(new[s] - values[s]) for s in mdp.states)`, ustaw `values = new` i zwróć `values, sweeps`, gdy `change < tol`.

</details>

<details>
<summary>Podpowiedź 3: extract_policy</summary>

Dla każdego stanu, który nie jest końcowy, przejdź po `mdp.actions` po kolei i pamiętaj najlepszą akcję i jej wartość. Zamień najlepszą tylko wtedy, gdy nowa wartość jest większa o więcej niż `TIE`. Przy remisie zostaje wtedy akcja wcześniejsza.

</details>

## Co zapamiętać

- Gdy model jest znany, najlepszą politykę da się policzyć bez jeżdżenia. Iteracja wartości powtarza aktualizację Bellmana dla wszystkich stanów, aż wartości przestaną się zmieniać.
- Wartość akcji to średnia ważona prawdopodobieństwami wyników: nagroda za ruch plus zdyskontowana wartość pola, na którym robot wyląduje, a gdy wynik kończy epizod, sama nagroda.
- Wartości rozchodzą się od stanów końcowych. Liczba przebiegów rośnie z odległością do celu, z poślizgiem i z γ.
- Polityka z wartości wybiera akcję o największej wartości, a nie ruch w stronę najlepszego sąsiada.
- Planowanie jest tak dobre jak model. Lekko błędny model daje dobrą politykę i fałszywą obietnicę, a bardzo błędny złą politykę.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/08_reinforcement_learning/03_value_iteration/](../../../solutions/08_reinforcement_learning/03_value_iteration/).
- Lekcja 8.4 pokazuje, co się dzieje, gdy nagroda nie wyraża tego, czego naprawdę chcemy, i jak ją kształtować, nie zmieniając najlepszej polityki.

## Bibliografia

- R. Bellman, *Dynamic Programming*, Princeton University Press, 1957.
- R. A. Howard, *Dynamic Programming and Markov Processes*, MIT Press, 1960.
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 17.1–17.2 (świat 4 × 3, iteracja wartości i iteracja polityki).
- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, rozdz. 4 (programowanie dynamiczne).
- D. P. Bertsekas, J. N. Tsitsiklis, „An analysis of stochastic shortest path problems”, *Mathematics of Operations Research* 16(3), 1991, s. 580–595.
