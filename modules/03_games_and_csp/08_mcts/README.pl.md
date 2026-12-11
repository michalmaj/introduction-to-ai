[English](README.md) | **Polski**

# Lekcja 3.8 — Monte Carlo Tree Search

**Opcjonalna** · Wymagania: 3.3 Funkcje oceny i ograniczona głębokość (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz cztery fazy przeszukiwania drzewa metodą Monte Carlo: wybór, rozwinięcie, symulację i propagację wstecz;
- policzysz ręcznie UCB1 i prześledzisz jedną iterację na małym drzewie;
- zaimplementujesz MCTS z losowymi rozgrywkami i powtarzalnym ziarnem;
- wyjaśnisz, na czym polega kompromis między eksploracją a eksploatacją i kiedy MCTS wygrywa z alfa-betą, a kiedy przegrywa.

## Problem

Alfa-beta z lekcji 3.3 potrzebuje funkcji oceny. Dla gry 5 × 5 zbudowaliśmy ją z linii, ale w wielu grach nikt nie umie podać dobrej oceny pozycji. Tak było przez lata z go: plansza 19 × 19, w typowej pozycji około 250 ruchów, a o tym, kto stoi lepiej, decydują subtelne układy kamieni. Najlepsze programy grały na poziomie amatorów.

Przełom przyniósł inny pomysł. Skoro nie umiemy ocenić pozycji, rozegrajmy z niej wiele partii losowymi ruchami i policzmy, jak często wygrywamy. Przeszukiwanie drzewa metodą Monte Carlo (*Monte Carlo tree search*, MCTS) rozwija ten pomysł w algorytm, który sam decyduje, które ruchy sprawdzać częściej. Na MCTS opierał się AlphaGo, który w 2016 roku pokonał Lee Sedola, jednego z najlepszych graczy świata. Zamiast całkiem losowych ruchów używał sieci neuronowych, ale szkielet przeszukiwania był ten sam co w tej lekcji.

## Intuicja

Wyobraź sobie, że w pozycji masz trzy ruchy i nie wiesz, który jest dobry. Z każdego rozgrywasz po kilka losowych partii. Z pierwszego wygrywasz 6 na 10, z drugiego 3 na 10. Kolejne partie warto grać częściej z pierwszego ruchu, bo pewnie jest lepszy, ale nie wyłącznie z niego, bo drugi mógł mieć pecha. To kompromis między **eksploatacją**, czyli graniem tego, co wygląda najlepiej, a **eksploracją**, czyli sprawdzaniem tego, co znamy słabo.

MCTS stosuje ten pomysł na każdym poziomie drzewa. Buduje drzewo stopniowo. W każdej iteracji schodzi wzdłuż obiecujących ruchów, dokłada jeden nowy węzeł, rozgrywa z niego jedną losową partię i zapisuje jej wynik w węzłach na swojej drodze. Po wielu iteracjach gra ruch, który odwiedził najczęściej.

## Model formalny i pseudokod

### Statystyki węzła

Węzeł drzewa MCTS to obiekt klasy `Node` z `introai.games.mcts`. Pamięta:

- `visits`, czyli N(*n*): ile rozgrywek przeszło przez węzeł;
- `total`, czyli U(*n*): sumę ich wyników dla gracza, który wykonał ruch prowadzący do tego węzła, czyli dla gracza, który ma ruch w jego rodzicu. Wygrana daje 1, remis 0,5, a przegrana 0;
- `untried`: ruchy, których dzieci jeszcze nie dodano, w kolejności `actions`; w stanie końcowym lista jest pusta;
- `children`, `parent`, `move` (ruch, który prowadzi od rodzica do węzła) i `state`.

Dlaczego wynik liczymy dla gracza z rodzica? Bo to on wybiera między dziećmi. W węźle, w którym ruch ma MIN, MIN porównuje dzieci według swoich wygranych, a nie według wygranych MAX. Iloraz U(*n*) / N(*n*) to średni wynik ruchu do *n* z punktu widzenia tego, kto go wybiera. Korzeń nie ma rodzica, więc jego `total` nie jest używany.

### Cztery fazy

Jedna iteracja ma cztery kroki:

1. **Wybór (SELECT).** Zacznij od korzenia. Dopóki węzeł nie ma niewypróbowanych ruchów i ma dzieci, przechodź do dziecka o największej wartości UCB1. Zatrzymasz się w węźle, który ma jeszcze niewypróbowany ruch, albo w węźle końcowym.
2. **Rozwinięcie (EXPAND).** Weź jeden niewypróbowany ruch tego węzła, usuń go z `untried`, dodaj jego dziecko i przejdź do niego. W tej lekcji bierzemy pierwszy ruch w kolejności `actions`. Ma to znaczenie w ćwiczeniu ręcznym, a testy przyjmują dowolny wybór (o losowym piszemy w sekcji „Czego testy nie sprawdzają”). Węzeł końcowy zostaje bez zmian.
3. **Symulacja (SIMULATE).** Z nowego węzła rozegraj partię do końca ruchami wybieranymi losowo, każdy z tym samym prawdopodobieństwem. Taką partię nazywa się rozgrywką (*playout*).
4. **Propagacja wstecz (BACK-PROPAGATE).** Idąc od nowego węzła do korzenia, dodaj każdemu węzłowi 1 do `visits`, a do `total` wynik rozgrywki dla gracza, który wykonał ruch do tego węzła.

Po ostatniej iteracji gramy ruch prowadzący do dziecka korzenia z największą liczbą odwiedzin.

### UCB1

Wybór korzysta ze wzoru UCB1 (*upper confidence bound*):

$$
\text{UCB1}(n) = \frac{U(n)}{N(n)} + c \cdot \sqrt{\frac{\ln N(\text{PARENT}(n))}{N(n)}}.
$$

Pierwszy składnik odpowiada za eksploatację: to średni wynik ruchu. Drugi odpowiada za eksplorację: rośnie, gdy rodzica odwiedzano często, a samo dziecko rzadko. Stała *c* ustala proporcje między nimi. Teoria podpowiada *c* = √2 i tej wartości używamy domyślnie. Wzór pochodzi z problemu wielorękiego bandyty, do którego wrócimy w [lekcji 8.1](../../08_reinforcement_learning/01_bandits/README.pl.md).

### Pseudokod

```text
MCTS-SEARCH(game, state, iterations, seed, c):
    rng ← generator liczb losowych z ziarnem seed
    root ← nowy węzeł ze stanem state
    powtórz iterations razy:
        leaf ← SELECT(root, c)
        child ← EXPAND(game, leaf)
        terminal ← SIMULATE(game, child.state, rng)
        BACK-PROPAGATE(game, child, terminal)
    zwróć (ruch dziecka korzenia o największym visits, root)

SELECT(n, c):
    dopóki n.untried jest puste i n.children nie jest puste:
        n ← dziecko n o największym UCB1 ze stałą c
    zwróć n

EXPAND(game, n):
    jeśli n.untried jest puste: zwróć n
    a ← pierwszy ruch z n.untried, usunięty z listy
    dodaj do n.children nowy węzeł ze stanem game.result(n.state, a), rodzicem n i ruchem a
    zwróć ten węzeł

SIMULATE(game, s, rng):
    dopóki s nie jest stanem końcowym:
        s ← game.result(s, ruch wylosowany przez rng z game.actions(s))
    zwróć s

BACK-PROPAGATE(game, n, terminal):
    dopóki n istnieje:
        n.visits ← n.visits + 1
        jeśli n ma rodzica:
            p ← game.to_move(stan rodzica n)
            n.total ← n.total + (game.utility(terminal, p) + 1) / 2
        n ← rodzic n
```

Wyrażenie (utility + 1) / 2 zamienia użyteczności −1, 0 i 1 na nagrody 0, 0,5 i 1.

### Losowość i powtarzalność

MCTS jest algorytmem losowym: z innym ziarnem buduje inne drzewo i czasem wybiera inny ruch. Żeby wynik dało się powtórzyć, cała losowość pochodzi z jednego generatora `random.Random(seed)`, tworzonego raz w `mcts_search` i przekazywanego do `simulate`. Moduł `random` bez własnego generatora korzysta ze wspólnego stanu, który zmienia każdy inny kod w programie, więc dwa przeszukiwania z tym samym ziarnem dałyby różne wyniki.

### Algorytm „w każdej chwili”

MCTS można przerwać po dowolnej iteracji i od razu zagrać najczęściej odwiedzany ruch. Więcej czasu daje lepszy ruch, ale każda chwila daje jakiś ruch. Takie algorytmy nazywa się algorytmami „w każdej chwili” (*anytime*). Alfa-beta z lekcji 3.3 potrzebuje do tego iteracyjnego pogłębiania.

### Ograniczenia

- **Pułapki taktyczne.** Losowe rozgrywki słabo wykrywają pozycje, w których jeden konkretny ruch przeciwnika wygrywa. Wśród wielu losowych dalszych ciągów ten jeden zdarza się rzadko, więc MCTS potrzebuje wielu iteracji, żeby go zauważyć.
- **Wiedza o grze wygrywa z liczbą iteracji.** Na planszy 5 × 5 (cztery w rzędzie) MCTS z losowymi rozgrywkami grał mecze z 12 partii przeciw alfa-becie na głębokość 2, raz bez funkcji oceny, raz z oceną przez linie ważone z lekcji 3.3. Wyniki MCTS (wygrane–remisy–porażki):

  | Przeciwnik | 100 iteracji | 300 | 1 000 | 3 000 | 10 000 |
  |---|---|---|---|---|---|
  | alfa-beta bez oceny | 6–3–3 | 6–3–3 | 9–0–3 | 11–1–0 | |
  | alfa-beta z liniami ważonymi | 1–0–11 | 1–2–9 | 2–2–8 | 3–5–4 | 2–7–3 |

  Z przeciwnikiem, który nic nie wie o grze, MCTS wygrywa większość partii od około 1 000 iteracji. Z przeciwnikiem, który ma dobrą ocenę, nawet 10 000 iteracji daje głównie remisy. Losowa rozgrywka to bardzo prosta ocena pozycji.
- **Wyniki zależą od ziarna.** Przy małej liczbie iteracji dwa ziarna potrafią wybrać różne ruchy. Testy lekcji używają więc stałych ziaren i progów z zapasem.

## Prześledź ręcznie

### Przykład rozwiązany

Tak wygląda drzewo MCTS po 10 iteracjach w małej grze zapisanej jako drzewo, jak w lekcji 3.1. ▲ i ▼ oznaczają, kto ma ruch w węźle. Liczby U/N przy węźle to jego statystyki, liczone dla gracza, który wykonał ruch prowadzący do węzła, czyli dla gracza z rodzica. Korzeń pokazuje tylko N. Przerywane węzły to ruchy niewypróbowane. Najniższy poziom drzewa gry to stany końcowe; liść K jest wart 0, czyli remis.

<!-- generated:mcts-tree example=mcts_worked lang=pl -->
```mermaid
graph TD
    A["▲ A 10"] --> B["▼ B 3/4"]
    A --> C["▼ C 1/3"]
    A --> D["▼ D 1/3"]
    B --> E["▲ E 0/1"]
    B --> F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E -.-> K(["K"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class K,L,N,O,P,Q,R,S,T,U,V untried
```
<!-- /generated -->

**Wybór.** W korzeniu A wybiera MAX, porównując statystyki B, C i D, które są liczone dla MAX. N(A) = 10:

- UCB1(B) = 3/4 + √2 · √(ln 10 / 4) ≈ 0,750 + 1,073 = 1,823;
- UCB1(C) = 1/3 + √2 · √(ln 10 / 3) ≈ 0,333 + 1,239 = 1,572;
- UCB1(D) = 1/3 + √2 · √(ln 10 / 3) ≈ 1,572.

Wybór idzie do B. Węzeł B nie ma niewypróbowanych ruchów, więc wybór idzie dalej. W B wybiera MIN, a statystyki E i F są liczone dla MIN. N(B) = 4:

- UCB1(E) = 0/1 + √2 · √(ln 4 / 1) ≈ 0 + 1,665 = 1,665;
- UCB1(F) = 0/2 + √2 · √(ln 4 / 2) ≈ 0 + 1,177 = 1,177.

Wybór idzie do E. MIN przegrał jedyną rozgrywkę przez E, ale E odwiedzono tylko raz, więc człon eksploracji przeważa. E ma niewypróbowane ruchy K i L, więc wybór się tu kończy. Liczby przy krawędziach to wartości UCB1, a grube krawędzie to droga wyboru:

<!-- generated:mcts-tree example=mcts_worked show=ucb lang=pl -->
```mermaid
graph TD
    A["▲ A 10"] ==>|1,82| B["▼ B 3/4"]
    A -->|1,57| C["▼ C 1/3"]
    A -->|1,57| D["▼ D 1/3"]
    B ==>|1,67| E["▲ E 0/1"]
    B -->|1,18| F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E -.-> K(["K"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class K,L,N,O,P,Q,R,S,T,U,V untried
```
<!-- /generated -->

**Rozwinięcie.** Pierwszym niewypróbowanym ruchem E jest K, więc do drzewa trafia węzeł K.

**Symulacja.** K jest stanem końcowym, więc rozgrywka kończy się od razu remisem.

**Propagacja wstecz.** Remis daje każdemu nagrodę 0,5. Każdy węzeł na drodze od K do A dostaje jedną wizytę więcej, a każdy oprócz korzenia dostaje do sumy 0,5: K ma teraz 0,5/1, E 0,5/2, B 3,5/5, a A ma 11 odwiedzin. Zmienione węzły są pogrubione:

<!-- generated:mcts-tree example=mcts_worked show=after lang=pl -->
```mermaid
graph TD
    A["▲ A 11"] --> B["▼ B 3,5/5"]
    A --> C["▼ C 1/3"]
    A --> D["▼ D 1/3"]
    B --> E["▲ E 0,5/2"]
    B --> F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E --> K(["K 0,5/1"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class L,N,O,P,Q,R,S,T,U,V untried
    classDef changed stroke-width:3px,font-weight:bold
    class A,B,E,K changed
```
<!-- /generated -->

### Twoja kolej

To drzewo ćwiczenia po 16 iteracjach. Poddrzew węzłów B i C nie narysowano, bo w tej iteracji nie mają znaczenia. Liście S, T, U i V są stanami końcowymi: S i U to wygrane MAX, T to przegrana MAX, a V to remis.

<!-- generated:mcts-tree example=mcts_exercise lang=pl -->
```mermaid
graph TD
    A["▲ A 16"] --> B["▼ B 6/8"]
    A --> C["▼ C 2/5"]
    A --> D["▼ D 1/3"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,S,T,U,V untried
```
<!-- /generated -->

Prześledź jedną iterację, z *c* = √2:

1. Policz UCB1 węzłów B, C i D, zaokrąglone do dwóch miejsc po przecinku, i wpisz je w `UCB_AT_ROOT`.
2. Zapisz w `SELECTED_PATH` węzły, przez które przechodzi wybór, od korzenia do węzła, w którym się zatrzymuje.
3. Dokończ iterację: rozwinięcie, symulację i propagację wstecz. Wpisz w `STATS_AFTER` pary (U, N) wszystkich węzłów poniżej korzenia: narysowanych B, C, D, I, J i węzła dodanego przez rozwinięcie.

## Własności

| | MCTS z UCB1 |
|---|---|
| Czas | proporcjonalny do liczby iteracji razy długość rozgrywki; liczbę iteracji wybierasz sam |
| Pamięć | jeden węzeł na iterację |
| Optymalność | przy liczbie iteracji dążącej do nieskończoności wybór w korzeniu dąży do ruchu minimaksowego; przy skończonej liczbie brak gwarancji |
| Wiedza o grze | żadna poza regułami: nie potrzebuje funkcji oceny |
| Przerwanie w dowolnej chwili | tak |

Tysiąc iteracji od pustej planszy trwa w wersji wzorcowej około 0,02 s w kółku i krzyżyku i około 0,1 s na planszy 5 × 5.

## Częste błędy

1. **Brak członu eksploracji.** UCB1 to tylko średni wynik U/N. Ruch, który przegrał pierwszą rozgrywkę, nie dostaje już drugiej szansy, a przeszukiwanie utyka na ruchu, który akurat miał szczęście.
2. **Logarytm z niewłaściwych odwiedzin.** W członie eksploracji stoi ln N(*n*) zamiast ln N(rodzica). Premia za rzadkie odwiedziny przestaje wtedy działać: dziecko odwiedzone raz dostaje premię 0, bo ln 1 = 0, a premia nie rośnie, gdy rodzica odwiedza się coraz częściej.
3. **Wybór tylko o jeden poziom.** Wybór bierze dziecko korzenia o największym UCB1 i od razu się zatrzymuje, nawet gdy to dziecko nie ma niewypróbowanych ruchów. Drzewo nie rośnie głębiej niż na dwa poziomy, więc o dalszych ruchach decydują już tylko losowe rozgrywki. To niemal zwykłe losowe rozgrywki z korzenia (*flat Monte Carlo*).
4. **Ruch zostaje niewypróbowany.** Rozwinięcie dodaje dziecko, ale nie usuwa jego ruchu z `untried`. Ten sam ruch jest dodawany wiele razy, a węzeł nigdy nie przestaje mieć niewypróbowanych ruchów.
5. **Rozgrywka, która nie jest losowa.** Symulacja zawsze gra pierwszy legalny ruch zamiast losowego. Wszystkie rozgrywki z danego węzła są wtedy jednakowe i nie mówią nic o tym, jak dobra jest pozycja.
6. **Losowość z modułu `random`.** Symulacja losuje ruchy funkcją `random.choice` zamiast `rng.choice`. Przeszukiwanie z tym samym ziarnem daje za każdym razem inny wynik, więc nie da się go powtórzyć ani sprawdzić.
7. **Każda nagroda dla gracza z korzenia.** Propagacja dodaje każdemu węzłowi wynik gracza, który ma ruch w korzeniu. W węzłach, w których wybiera przeciwnik, wybór szuka wtedy ruchów najlepszych dla nas, a nie dla niego. Przeszukiwanie zakłada, że przeciwnik nam pomaga, i przegapia jego najgroźniejsze odpowiedzi.
8. **Remis liczony jak porażka.** Remis daje 0 zamiast 0,5. Ruchy, które pewnie remisują, wyglądają wtedy jak przegrane, a przeszukiwanie woli ryzyko.
9. **Stała *c* gubi się po drodze.** `mcts_search` dostaje `c`, ale wywołuje `select(root)` bez niego, więc wybór zawsze używa domyślnego √2. Przeszukiwanie działa, tylko zmiana *c* nic nie daje, a eksperyment 4 w notebooku pokazuje wszędzie ten sam wynik.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: jedna iteracja ręcznie

Wypełnij w `task.py` słowniki `UCB_AT_ROOT` i `STATS_AFTER` oraz listę `SELECTED_PATH` dla drzewa z sekcji „Twoja kolej”. Wartości UCB1 test przyjmuje z dokładnością do 0,005.

### Część B: implementacja

Zaimplementuj w `task.py` sześć funkcji. Klasę `Node` dostajesz gotową:

- `ucb1(node, c)`: wartość UCB1 węzła, który ma rodzica i był odwiedzony;
- `select(node, c)`: wybór od węzła `node` w dół, zwraca węzeł, w którym się zatrzymał;
- `expand(game, node)`: dodaje dziecko jednego niewypróbowanego ruchu i je zwraca; węzeł końcowy zwraca bez zmian;
- `simulate(game, state, rng)`: rozgrywka losowymi ruchami wybieranymi przez `rng`, zwraca stan końcowy;
- `backpropagate(game, node, terminal)`: liczy rozgrywkę zakończoną w `terminal` w każdym węźle od `node` do korzenia;
- `mcts_search(game, state, iterations, seed, c)`: tworzy `random.Random(seed)` i korzeń, wykonuje `iterations` iteracji, przekazując `c` do wyboru, i zwraca parę `(ruch, korzeń)`. Ruch prowadzi do dziecka korzenia z największą liczbą odwiedzin, a gdy gra już się skończyła, jest `None`.

Domyślnie *c* = √2. Testy sprawdzają każdą funkcję osobno na małych drzewach, a całe przeszukiwanie na stałych ziarnach: w pozycjach kółka i krzyżyka, w których tylko jeden ruch nie przegrywa, musi go znaleźć w co najmniej 9 ziarnach na 10.

`task.py` nie importuje `introai.games.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/03_games_and_csp/08_mcts
```

Komunikaty błędów mówią, która własność jest złamana. Zacznij od testów pojedynczych funkcji: jeśli przechodzą, a przeszukiwanie nie znajduje dobrych ruchów, sprawdź, czyje nagrody dodaje propagacja.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Siły gry poza kilkoma pozycjami.** Testy sprawdzają pięć pozycji. MCTS, który je przechodzi, może grać słabo w innych.
- **Szybkości.** Wolny kod przejdzie, jeśli zmieści się w limicie kroków. W meczach w notebooku będzie Ci przeszkadzać.
- **Wyboru niewypróbowanego ruchu.** Testy przyjmują dowolny sposób, także losowy, o ile korzysta z tego samego `rng`. Testy wywołują `expand(game, node)` bez generatora, więc jeśli chcesz losować, dodaj do `expand` parametr `rng=None` i przekazuj go z `mcts_search`.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, dlaczego wybór w ćwiczeniu idzie tą, a nie inną drogą.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.games.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Ile iteracji potrzebuje MCTS, żeby w trzech pozycjach z jednym dobrym ruchem znaleźć go w większości ziaren?
2. Jak rozkładają się odwiedziny dzieci korzenia na pustej planszy po 1 000 i 10 000 iteracji?
3. Jak MCTS gra na planszy 5 × 5 z alfa-betą bez oceny i z oceną przez linie ważone?
4. Jak stała eksploracji *c* wpływa na to, czy MCTS znajdzie jedyny dobry ruch?

## Pytania kontrolne

1. Porównaj w ćwiczeniu węzły B i D. Który składnik UCB1 rozstrzyga o wyborze w korzeniu i dlaczego?
2. Dlaczego statystyki węzła liczy się dla gracza, który wykonał ruch do tego węzła, a nie dla gracza z korzenia?
3. Dlaczego MCTS potrzebuje około 10 000 iteracji, żeby dotrzymać kroku alfa-becie na głębokość 2 z liniami ważonymi, a z alfa-betą bez oceny wygrywa już od około 1 000?
4. Co się dzieje przy *c* = 0? Podaj przykład z ćwiczenia albo z notebooka.
5. Jak MCTS mógłby skorzystać z funkcji oceny z lekcji 3.3?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: od czego zacząć</summary>

Pisz funkcje po kolei i po każdej uruchamiaj testy: `ucb1`, `select`, `expand`, `simulate`, `backpropagate`, a na końcu `mcts_search`, która tylko je wywołuje. Każda z pierwszych pięciu ma kilka linijek. Pseudokod z sekcji „Model formalny” odpowiada im prawie linijka w linijkę.

</details>

<details>
<summary>Podpowiedź 2: propagacja wstecz</summary>

Gracz, którego wynik dodajesz do `node.total`, to `game.to_move(node.parent.state)`: ten, kto wybierał ruch do `node`. Jego nagroda to `(game.utility(terminal, gracz) + 1) / 2`. Korzeń dostaje tylko wizytę. Pętla `while node is not None:` kończy się na korzeniu, bo jego `parent` to `None`.

</details>

<details>
<summary>Podpowiedź 3: przeszukiwanie nie znajduje dobrych ruchów</summary>

Sprawdź po kolei: czy `select` schodzi w głąb, a nie tylko o jeden poziom; czy `expand` usuwa ruch z `untried`; czy propagacja dodaje nagrodę gracza z rodzica, a nie gracza z korzenia. Jeśli wyniki zmieniają się między uruchomieniami z tym samym ziarnem, gdzieś korzystasz z modułu `random` zamiast z `rng`.

</details>

## Co zapamiętać

- MCTS buduje drzewo stopniowo, w iteracjach złożonych z wyboru, rozwinięcia, symulacji i propagacji wstecz.
- UCB1 łączy średni wynik ruchu z premią za rzadkie odwiedziny. Stała *c* ustala, ile eksploracji dostaje przeszukiwanie.
- Statystyki węzła są liczone dla gracza, który wykonał ruch prowadzący do tego węzła. Dzięki temu każdy gracz wybiera ruchy najlepsze dla siebie.
- MCTS nie potrzebuje funkcji oceny i można go przerwać w dowolnej chwili, ale z dobrą oceną wiedza o grze często wygrywa z liczbą iteracji.
- Algorytm losowy da się sprawdzać i powtarzać, jeśli cała losowość pochodzi z jednego generatora z ziarnem.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/03_games_and_csp/08_mcts/](../../../solutions/03_games_and_csp/08_mcts/).
- To ostatnia lekcja o grach. Kompromis między eksploracją a eksploatacją wraca w module 8, w [lekcji 8.1](../../08_reinforcement_learning/01_bandits/README.pl.md) o wielorękich bandytach, skąd pochodzi wzór UCB1.

## Bibliografia

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 5.4 (przeszukiwanie drzewa metodą Monte Carlo).
- L. Kocsis, C. Szepesvári, *Bandit based Monte-Carlo planning*, w: *Machine Learning: ECML 2006*, LNCS 4212, Springer, 2006, s. 282–293.
- C. B. Browne i in., *A survey of Monte Carlo tree search methods*, IEEE Transactions on Computational Intelligence and AI in Games 4(1), 2012, s. 1–43.
- D. Silver i in., *Mastering the game of Go with deep neural networks and tree search*, Nature 529, 2016, s. 484–489.
