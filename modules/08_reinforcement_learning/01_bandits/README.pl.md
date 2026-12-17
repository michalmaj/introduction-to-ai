[English](README.md) | **Polski**

# Lekcja 8.1 — Eksploracja i eksploatacja: wielorękie bandyty

**Core** · Wymagania: 2.5 Porównanie strategii przeszukiwania oraz 6.3 Decyzje przy niepewności (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz, czym uczenie ze wzmocnieniem różni się od uczenia z etykietami z modułu 7;
- oszacujesz wartość akcji średnią z nagród i zaktualizujesz ją po każdej nowej nagrodzie, także ze stałym krokiem;
- zaimplementujesz wybór ε-zachłanny i UCB1 oraz pętlę, w której robot uczy się, która stacja ładowania jest najczęściej wolna;
- zmierzysz żal strategii i wyjaśnisz, dlaczego strategia zachłanna utyka przy gorszej stacji;
- dobierzesz sposób oszacowania do świata, który się zmienia, i ocenisz, ile kosztuje eksploracja.

## Problem

W magazynie stoi pięć stacji ładowania, ponumerowanych od 0 do 4. Robot kilkadziesiąt razy na dobę jedzie się naładować i musi wybrać stację. Gdy stacja jest wolna, ładuje się od razu. Gdy jest zajęta, czeka 20 minut. Stacje są zajmowane różnie często, bo stoją w różnych miejscach hali, ale nikt nie zapisał, jak często. Robot musi się tego dowiedzieć sam, z własnych przyjazdów.

Każdy przyjazd czegoś uczy i każdy coś kosztuje. Jeśli robot zawsze jeździ do stacji, która dotąd wypadała najlepiej, może nigdy nie odkryć lepszej. Jeśli często sprawdza inne stacje, traci minuty przy stacjach, o których już wie, że są gorsze. To jest **dylemat eksploracji i eksploatacji**: korzystać z tego, co już wiadomo, czy sprawdzić coś, co może okazać się lepsze.

## Intuicja

W module 7 każdy przykład miał etykietę: serwis zapisał, która naprawa była właściwa. Tutaj nikt nie powie robotowi, która stacja była najlepszym wyborem. Robot dowiaduje się tylko, jak wyszło to, co sam wybrał: stacja była wolna albo zajęta. Taką informację zwrotną nazywamy **nagrodą**, a uczenie się z nagród za własne działania to **uczenie ze wzmocnieniem** (*reinforcement learning*).

Najprostszy przypadek to jedna decyzja powtarzana wiele razy, bez żadnego stanu świata, który by się zmieniał. To **problem wielorękiego bandyty** (*multi-armed bandit*). Nazwa pochodzi od automatu do gry z ramieniem, „jednorękiego bandyty”. Gracz stoi przed kilkoma takimi automatami i nie wie, który wypłaca najczęściej. Stacje ładowania to ramiona, a przyjazd to pociągnięcie ramienia.

W lekcji 6.3 robot wybierał akcję o największej oczekiwanej użyteczności, ale znał prawdopodobieństwa. Tutaj musi je dopiero poznać, a poznaje je, wybierając.

## Wartość akcji i jej oszacowanie

Nagroda za przyjazd do stacji *a* to 1, gdy stacja jest wolna, i 0, gdy jest zajęta. **Wartość** stacji *q*(*a*) to oczekiwana nagroda, czyli prawdopodobieństwo, że stacja jest wolna. Robot jej nie zna, więc ją szacuje. Najprostsze **oszacowanie** *Q*(*a*) to średnia nagród, które dotąd dostał przy tej stacji. Robot, który przyjechał do niej 4 razy i zastał ją wolną 3 razy, szacuje jej wartość na 0,75.

Robot nie musi pamiętać wszystkich nagród. Po *n*-tej nagrodzie *r* nowa średnia to

$$Q_n = Q_{n-1} + \frac{1}{n}\,\bigl(r - Q_{n-1}\bigr).$$

To ten sam wzór co zwykła średnia, tylko liczony krok po kroku: nowe oszacowanie = stare oszacowanie + krok · (nagroda − stare oszacowanie). Różnica *r* − *Q* mówi, jak bardzo nagroda zaskoczyła robota, a krok 1/*n* maleje, więc każda kolejna nagroda zmienia średnią coraz mniej. Ten schemat wróci w lekcji 8.2, gdzie robot uczy się z nagród całych przejazdów.

**Stały krok.** Zamiast 1/*n* można brać stały krok α, np. 0,1:

$$Q \leftarrow Q + \alpha\,(r - Q).$$

Wtedy nowe nagrody liczą się bardziej niż stare: nagroda sprzed *k* przyjazdów ma wagę α(1 − α)<sup>*k*</sup>, która maleje wykładniczo. Takie oszacowanie zapomina przeszłość, a to przydaje się, gdy świat się zmienia. Ma też wadę: zaczyna od *Q* = 0, więc pierwsze oszacowania są zaniżone, a startowe zero waży w nich jeszcze przez kilka przyjazdów.

<!-- generated:estimate-trace example=estimate_worked lang=pl -->
Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): 0, 1, 1, 0. Stały krok α = 0,5.

Średnia: *Q* ← *Q* + (*r* − *Q*) / *n*. Stały krok: *Q* ← *Q* + α · (*r* − *Q*). Oba oszacowania zaczynają od *Q* = 0.

| Przyjazd *n* | Nagroda *r* | Średnia | Stały krok |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 0,5 | 0,5 |
| 3 | 1 | ≈ 0,6667 | 0,75 |
| 4 | 0 | 0,5 | 0,375 |
<!-- /generated -->

## Strategia zachłanna i dlaczego utyka

Najprostsza strategia: najpierw odwiedź każdą stację raz, a potem zawsze jedź do stacji o najwyższym oszacowaniu. Przy remisie wybierz niższy numer. To **strategia zachłanna** (*greedy*): zawsze eksploatuje i nigdy nie eksploruje.

<!-- generated:bandit-trace example=greedy_worked lang=pl -->
Robot najpierw odwiedza każdą stację raz, a potem zawsze jedzie do stacji o najwyższym oszacowaniu, czyli najwyższej średniej nagród (remis: niższy numer). W nawiasach są oszacowania stacji 0, 1 i 2; kreska oznacza stację jeszcze nieodwiedzoną.

| Ładowanie | Oszacowania przed | Wybór | Dlaczego | Nagroda | Oszacowanie wybranej po |
|---|---|---|---|---|---|
| 1 | (–; –; –) | 0 | nieodwiedzona | 1 | 1 |
| 2 | (1; –; –) | 1 | nieodwiedzona | 0 | 0 |
| 3 | (1; 0; –) | 2 | nieodwiedzona | 1 | 1 |
| 4 | (1; 0; 1) | 0 | najwyższe oszacowanie, remis → niższy numer | 0 | 0,5 |
| 5 | (0,5; 0; 1) | 2 | najwyższe oszacowanie | 1 | 1 |
| 6 | (0,5; 0; 1) | 2 | najwyższe oszacowanie | 0 | ≈ 0,667 |
| 7 | (0,5; 0; 0,667) | 2 | najwyższe oszacowanie | 0 | 0,5 |
| 8 | (0,5; 0; 0,5) | 0 | najwyższe oszacowanie, remis → niższy numer | 1 | ≈ 0,667 |

Prawdziwe prawdopodobieństwa, że stacje 0, 1 i 2 są wolne: (0,5; 0,8; 0,55). Najlepsza jest stacja 1, ale po jednym pechowym przyjeździe ma oszacowanie 0 i zachłanny robot już do niej nie wraca.
<!-- /generated -->

Jeden pechowy przyjazd wystarczy. Stacja 1 ma oszacowanie 0, a pozostałe mają oszacowania dodatnie, które nigdy nie spadną do zera, bo każda z nich bywa wolna. Zachłanny robot nie ma więc żadnego powodu, żeby wrócić do stacji 1, i nigdy nie dowie się, że jest najlepsza. W eksperymencie 2 zachłanny robot utyka w ten sposób przy gorszej stacji w ponad 40% przebiegów.

## Eksploracja ε-zachłanna

Najprostsze lekarstwo to czasem wybrać na chybił trafił. **Strategia ε-zachłanna**: z prawdopodobieństwem ε robot losuje jedną ze wszystkich *k* stacji, a w przeciwnym razie jedzie do stacji o najwyższym oszacowaniu. Losowanie obejmuje też najlepszą stację, więc wybiera ją z prawdopodobieństwem 1 − ε + ε/*k*, a każdą inną z prawdopodobieństwem ε/*k*. Nieodwiedzone stacje, tak jak w strategii zachłannej, mają pierwszeństwo.

<!-- generated:epsilon-table example=epsilon_worked lang=pl -->
Oszacowania stacji (każda była już odwiedzona), ε = 0,1:

| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Oszacowanie | 0,3 | 0,8 | 0,5 |

Zachłanny wybór to stacja 1. Z prawdopodobieństwem 1 − ε = 0,9 robot jedzie do niej, a z prawdopodobieństwem ε = 0,1 losuje jedną z 3 stacji, każdą z szansą ε / 3 ≈ 0,0333, także stację 1.

| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo wyboru | ≈ 0,0333 | 0,9 + ε / 3 ≈ 0,9333 | ≈ 0,0333 |
<!-- /generated -->

Przy ε > 0 robot co jakiś czas sprawdza każdą stację, więc w końcu pozna każdą dobrze. Płaci za to stale: nawet gdy już wie, która stacja jest najlepsza, w ułamku ε przyjazdów losuje stację, więc do innej niż najlepsza jedzie w ułamku ε(*k* − 1)/*k* przyjazdów. Małe ε oznacza wolne poznawanie, a duże ε dużą stałą stratę.

Inny sposób na eksplorację to **optymistyczne wartości początkowe**. Robot zaczyna od oszacowań równych 1, jakby każda stacja była zawsze wolna, i aktualizuje je ze stałym krokiem α. Każda stacja wydaje mu się wtedy atrakcyjna, dopóki kilka przyjazdów nie obniży jej oszacowania. Przy średniej to nie działa: pierwsza nagroda od razu zastępuje startową jedynkę, więc optymizm daje tylko tyle co pierwszeństwo nieodwiedzonych stacji, które i tak stosujemy. W tej lekcji tego sposobu nie implementujemy, ale wróci w lekcji 8.2.

## UCB1: optymizm wobec niepewności

ε-zachłanny robot eksploruje na ślepo: losuje także stacje, o których już wie bardzo dużo. Lepiej sprawdzać tam, gdzie wiedza jest niepewna. **UCB1** (*upper confidence bound*) dodaje do oszacowania premię za niepewność:

$$\text{UCB1}(a) = Q(a) + c \cdot \sqrt{\frac{\ln t}{N(a)}},$$

gdzie *N*(*a*) to liczba przyjazdów do stacji *a*, a *t* to liczba wszystkich dotychczasowych ładowań. Robot wybiera stację o największej wartości UCB1 (przy remisie niższy numer), a stację nieodwiedzoną wybiera, zanim w ogóle użyje wzoru, bo jej *N*(*a*) = 0.

Premia rośnie powoli wraz z *t* i maleje, gdy stacja jest często odwiedzana. Rzadko odwiedzana stacja ma dużą premię i robot w końcu do niej wróci, nawet jeśli jej oszacowanie jest niskie. Pechowa stacja 1 z przykładu zachłannego nie zostanie więc porzucona na zawsze. To zasada **optymizmu wobec niepewności**: zachowuj się tak, jakby niepewna stacja była tak dobra, jak tylko pozwala na to Twoja wiedza o niej.

Jeśli robiłeś opcjonalną lekcję 3.8, znasz już ten wzór. Tam *U*(*n*)/*N*(*n*) to średni wynik ruchu, czyli nasze *Q*(*a*), a *N*(PARENT(*n*)) to liczba odwiedzin rodzica, czyli nasze *t*. MCTS wybiera ruchy w drzewie gry tak, jak robot wybiera stacje. Stała *c* ustala równowagę między oszacowaniem a premią. Teoria (Auer i in., 2002) proponuje *c* = √2 i tę wartość przyjmujemy domyślnie.

<!-- generated:ucb-table example=ucb_worked lang=pl -->
Po *t* = 10 ładowaniach, ln *t* ≈ 2,3026:

| Stacja | Przyjazdy *n* | Oszacowanie *Q* |
|---|---|---|
| 0 | 5 | 0,6 |
| 1 | 3 | ≈ 0,6667 |
| 2 | 2 | 0,5 |

| Stacja | Premia, *c* = √2 | UCB1, *c* = √2 | Premia, *c* = 0,5 | UCB1, *c* = 0,5 |
|---|---|---|---|---|
| 0 | ≈ 0,9597 | ≈ 1,5597 | ≈ 0,3393 | ≈ 0,9393 |
| 1 | ≈ 1,239 | ≈ 1,9056 | ≈ 0,438 | ≈ 1,1047 |
| 2 | ≈ 1,5174 | ≈ 2,0174 | ≈ 0,5365 | ≈ 1,0365 |

Premia to *c* · √(ln *t* / *n*), a UCB1 to *Q* + premia. Przy *c* = √2 robot wybiera stację 2, a przy *c* = 0,5 stację 1.
<!-- /generated -->

## Żal

Jak porównać strategie? Każdy przyjazd do stacji gorszej niż najlepsza kosztuje średnio różnicę ich wartości. **Żal** (*regret*) po *T* przyjazdach to suma tych różnic:

$$\text{żal}(T) = \sum_{t=1}^{T} \bigl(q^* - q(a_t)\bigr),$$

gdzie *q*\* to wartość najlepszej stacji, a *a*<sub>*t*</sub> to stacja wybrana przy *t*-tym przyjeździe. Żal mówi, ile wolnych przyjazdów robot stracił średnio przez to, że nie wiedział, która stacja jest najlepsza. Pomnożony przez 20 daje stracone minuty. Liczy się go z prawdziwymi wartościami, więc da się go zmierzyć tylko w symulacji, w której je znamy.

<!-- generated:regret-table example=regret_worked lang=pl -->
| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo, że jest wolna | 0,4 | 0,7 | 0,6 |

Kolejne wybory robota: 0, 1, 2, 1, 1.

Najlepsza jest stacja 1 (0,7). Żal jednego ładowania to 0,7 minus prawdopodobieństwo wybranej stacji.

| Ładowanie | Stacja | Żal | Łączny żal |
|---|---|---|---|
| 1 | 0 | 0,7 − 0,4 = 0,3 | 0,3 |
| 2 | 1 | 0 | 0,3 |
| 3 | 2 | 0,7 − 0,6 = 0,1 | 0,4 |
| 4 | 1 | 0 | 0,4 |
| 5 | 1 | 0 | 0,4 |

Po 5 ładowaniach łączny żal wynosi 0,4: tyle wolnych przyjazdów robot stracił średnio przez to, że nie zawsze wybierał najlepszą stację.
<!-- /generated -->

Strategie różnią się tym, jak rośnie ich żal:

- **zachłanna:** w przebiegach, w których utknie, traci przy każdym przyjeździe tyle samo, więc jej średni żal rośnie liniowo;
- **ε-zachłanna:** eksploruje do końca w stałym tempie ε, więc też ma żal liniowy, tylko z mniejszym nachyleniem;
- **UCB1:** coraz rzadziej wraca do gorszych stacji, a jej żal rośnie jak ln *T*. Lai i Robbins (1985) pokazali, że żadna strategia, która dobrze radzi sobie przy wszystkich możliwych szansach stacji, nie może mieć żalu rosnącego wolniej niż logarytm. UCB1 jest więc pod tym względem optymalny co do rzędu.

Gwarancja logarytmiczna dotyczy jednak długiego horyzontu i mówi o rzędzie wzrostu, a nie o stałej. W eksperymencie 2 UCB1 ze stałą √2 po 1000 ładowaniach ma większy żal niż strategia zachłanna, bo bardzo długo sprawdza stacje, o których wie już dość dużo. Mniejsza stała działa tu dużo lepiej.

## Pseudokod

*k* to liczba stacji, czyli długość list *Q* i *N*; stacje mają numery od 0 do *k* − 1.

```text
function UPDATE-ESTIMATE(Q, n, r, α) returns a number
    if n < 1 then error                                  ▷ n includes this reward
    step ← 1/n if α is none, else α
    return Q + step × (r − Q)

function FIRST-UNVISITED(N) returns a station or none
    return the lowest station a with N[a] = 0, or none

function EPSILON-GREEDY(Q, N, ε, rng) returns a station
    a ← FIRST-UNVISITED(N)
    if a is not none then return a
    if rng.random() < ε then
        return rng.randrange(k)                          ▷ any of the k stations, the best too
    return the station with the highest Q                ▷ a tie: the lowest number

function UCB1(Q, N, c) returns a station
    a ← FIRST-UNVISITED(N)
    if a is not none then return a
    t ← N[0] + N[1] + … + N[k − 1]                       ▷ charges so far
    return the station with the highest Q[a] + c × √(ln t / N[a])   ▷ a tie: the lowest number

function RUN-BANDIT(stations, choose, steps, rng, α) returns choices, rewards
    Q ← k zeros; N ← k zeros; choices, rewards ← empty lists
    repeat steps times
        a ← choose(Q, N, rng)
        r ← stations.charge(a, rng)                      ▷ 1 if free, 0 if occupied
        N[a] ← N[a] + 1
        Q[a] ← UPDATE-ESTIMATE(Q[a], N[a], r, α)
        append a to choices and r to rewards
    return choices, rewards
```

## Świat, który się zmienia

Do tej pory szanse stacji były stałe. Załóżmy, że po 500 ładowaniach przy najlepszej stacji zaczyna się ustawiać kolejka i zastaje się ją wolną dużo rzadziej. Średnia ze wszystkich przyjazdów reaguje wolno: po 400 udanych przyjazdach kilkanaście nieudanych prawie jej nie rusza. Oszacowanie ze stałym krokiem α waży ostatnie przyjazdy najbardziej, więc szybciej zauważa zmianę. Ceną jest większy szum: nawet gdy nic się nie zmienia, oszacowanie skacze po każdym pechowym przyjeździe. Eksperyment 4 mierzy obie strony.

## Próbkowanie Thompsona

Jest jeszcze inna droga, która korzysta z twierdzenia Bayesa z lekcji 6.1. Robot trzyma o każdej stacji **przekonanie**: rozkład prawdopodobieństwa jej szansy na wolne miejsce. Na początku każda szansa od 0 do 1 jest równie możliwa. Po każdym przyjeździe przekonanie o tej stacji jest aktualizowane twierdzeniem Bayesa. Dla nagród 0/1 wychodzi rozkład beta, który zależy tylko od liczby przyjazdów udanych i nieudanych.

**Próbkowanie Thompsona** (Thompson, 1933) przed każdym przyjazdem losuje z przekonania o każdej stacji jedną prawdopodobną szansę i jedzie do stacji, której wylosowana szansa jest największa. Stacja dobrze znana i zła prawie nigdy nie wylosuje dużej szansy. Stacja mało znana czasem wylosuje dużą i zostanie sprawdzona. Eksploracja wynika więc wprost z niepewności, bez parametru do strojenia. W eksperymentach 3 i 5 próbkowanie Thompsona z pakietu kursu (`thompson`) wypada prawie tak dobrze jak UCB1 z dobrze dobraną stałą.

## Ograniczenia

- **Stałe i niezależne stacje.** Model zakłada, że szansa każdej stacji jest stała i nie zależy od pory dnia ani od innych robotów. Kolejka z eksperymentu 4 to najprostsze odstępstwo od tego założenia.
- **Brak stanu.** Każda decyzja jest osobna i nie zmienia sytuacji, w której zapada następna. Robot w hali, który decyduje ruch po ruchu, potrzebuje więcej: tym zajmuje się lekcja 8.2.
- **Prawdziwy koszt eksploracji.** Każde „sprawdzenie” gorszej stacji to prawdziwe minuty czekania. W praktyce strategie najpierw sprawdza się w symulacji, a eksplorację na prawdziwych robotach ogranicza się albo z czasem wyłącza.
- **Żal tylko w symulacji.** Żal liczy się z prawdziwymi szansami, których w rzeczywistości nikt nie zna. To miara do porównywania strategii w eksperymentach, a nie coś, co robot może obserwować.

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: oszacowania po kolejnych nagrodach (sekcja o wartości akcji), zachłanny robot (sekcja o strategii zachłannej), wybór ε-zachłanny, UCB1 i żal.

### Twoja kolej

**1. Oszacowania.** Wyniki przyjazdów do jednej stacji:

<!-- generated:estimate-trace example=estimate_exercise lang=pl show=inputs -->
Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): 1, 0, 0, 1, 1. Stały krok α = 0,5.
<!-- /generated -->

**2. Wybór ε-zachłanny.** Robot zna już każdą stację:

<!-- generated:epsilon-table example=epsilon_exercise lang=pl show=inputs -->
Oszacowania stacji (każda była już odwiedzona), ε = 0,2:

| Stacja | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Oszacowanie | 0,5 | 0,7 | 0,7 | 0,4 | 0,65 |
<!-- /generated -->

**3. UCB1.** Stan wiedzy robota po 20 ładowaniach:

<!-- generated:ucb-table example=ucb_exercise lang=pl show=inputs -->
Po *t* = 20 ładowaniach, ln *t* ≈ 2,9957:

| Stacja | Przyjazdy *n* | Oszacowanie *Q* |
|---|---|---|
| 0 | 8 | 0,625 |
| 1 | 6 | 0,5 |
| 2 | 2 | 0,5 |
| 3 | 4 | 0,75 |
<!-- /generated -->

**4. Żal.** Robot, który wybiera spośród trzech stacji:

<!-- generated:regret-table example=regret_exercise lang=pl show=inputs -->
| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo, że jest wolna | 0,5 | 0,8 | 0,6 |

Kolejne wybory robota: 0, 1, 2, 2, 1, 2, 2, 2.
<!-- /generated -->

Wpisz w `task.py`:

- `MEAN_AFTER_5`: średnią po pięciu nagrodach z punktu 1;
- `CONSTANT_STEP_AFTER_5`: oszacowanie ze stałym krokiem α = 0,5 po tych samych nagrodach, zaczynając od 0;
- `GREEDY_STATION`: stację, którą robot z punktu 2 wybiera, gdy nie losuje;
- `P_GREEDY`: prawdopodobieństwo, że wybierze tę stację;
- `P_OTHER`: prawdopodobieństwo, że wybierze jedną konkretną z pozostałych stacji;
- `UCB_STATION_2`: wartość UCB1 stacji 2 z punktu 3 przy *c* = √2;
- `CHOICE_SQRT2` i `CHOICE_HALF`: stacje, które wybierze UCB1 przy *c* = √2 i przy *c* = 0,5;
- `REGRET`: łączny żal po ośmiu ładowaniach z punktu 4.

## Własności

| | Zachłanna | ε-zachłanna | UCB1 | Próbkowanie Thompsona |
|---|---|---|---|---|
| Jak eksploruje | wcale (poza pierwszą wizytą) | losowo, stale w ε przyjazdów | tam, gdzie niepewność jest duża | losowo, tam, gdzie niepewność jest duża |
| Parametr | brak | ε | *c* | rozkład początkowy |
| Losowość wyboru | nie | tak | nie | tak |
| Żal na długim horyzoncie | liniowy | liniowy | logarytmiczny | logarytmiczny |
| Świat, który się zmienia | ze stałym krokiem α | ze stałym krokiem α | wymaga zmian we wzorze | wymaga zmian w przekonaniach |

## Częste błędy

1. **Średnia z ostatnich dwóch.** `update_estimate` bez `alpha` zwraca (*Q* + *r*) / 2 zamiast średniej ze wszystkich nagród. Ostatnia nagroda waży wtedy zawsze połowę, a oszacowanie nigdy się nie uspokaja.
2. **Stały krok, który nie jest stały.** `update_estimate` pomija `alpha` i zawsze liczy średnią. Robot nie zauważa wtedy zmian w świecie, choć miał ze stałym krokiem właśnie po to.
3. **Remis dla ostatniej stacji.** Przy równych oszacowaniach wybór pada na stację o najwyższym numerze, a nie na najniższy.
4. **Eksploracja, która omija najlepszą stację.** Losowanie w `epsilon_greedy` wybiera tylko spośród stacji innych niż najlepsza. Najlepsza ma wtedy prawdopodobieństwo 1 − ε zamiast 1 − ε + ε/*k*, a pozostałe za dużo.
5. **Losowość z modułu `random`.** `epsilon_greedy` losuje funkcjami `random.random` i `random.randrange` zamiast metodami `rng`. Przebieg z tym samym ziarnem daje wtedy za każdym razem co innego.
6. **UCB1 przed odwiedzeniem każdej stacji.** `ucb1` od razu liczy wzór, choć któraś stacja ma *N*(*a*) = 0. Wzór dzieli przez zero.
7. **ln złej liczby.** `ucb1` bierze logarytm z liczby przyjazdów do danej stacji zamiast z liczby wszystkich ładowań *t*. Premia przestaje wtedy rosnąć dla stacji, które długo czekają na odwiedziny.
8. **Liczby przyjazdów, które stoją w miejscu.** `run_bandit` nie zwiększa licznika stacji po ładowaniu. Strategie widzą wtedy wciąż same zera i uważają każdą stację za nieodwiedzoną, więc robot jeździ ciągle do stacji 0.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną, a numery stacji zapisz jako liczby całkowite. Testy porównują numery stacji dokładnie, a pozostałe liczby z błędem do 0,002. Pierwiastek i logarytm naturalny policz kalkulatorem albo w Pythonie (`math.sqrt`, `math.log`).

### Część B: implementacja

Zaimplementuj w `task.py` cztery funkcje według pseudokodu:

- `update_estimate(estimate, count, reward, alpha=None)`: nowe oszacowanie po nagrodzie `reward`, która jest `count`-tą nagrodą stacji. Bez `alpha` to średnia, z `alpha` krok jest stały. `count` mniejsze niż 1 zgłasza `ValueError`;
- `epsilon_greedy(estimates, counts, epsilon, rng)`: numer wybranej stacji;
- `ucb1(estimates, counts, c=math.sqrt(2))`: numer wybranej stacji;
- `run_bandit(stations, choose, steps, rng, alpha=None)`: para list (wybory, nagrody) po `steps` ładowaniach. `len(stations)` to liczba stacji, a `stations.charge(station, rng)` daje 1 albo 0. Strategia `choose` to funkcja wywoływana jako `choose(estimates, counts, rng)`, np. `lambda q, n, rng: ucb1(q, n, 0.5)`.

Stacje numerujemy od 0, jak indeksy listy. Przy remisie wygrywa niższy numer. Cała losowość pochodzi z przekazanego `rng`. Żadna funkcja nie zmienia argumentów.

Testy sprawdzają:

- `update_estimate`: średnią po kolejnych nagrodach, stały krok, pierwszą nagrodę stacji i `ValueError` dla `count` mniejszego niż 1;
- `epsilon_greedy`: pierwszeństwo nieodwiedzonych stacji (także przy ε = 1), wybór najwyższego oszacowania przy ε = 0, remisy, częstości wyborów w 20 000 losowaniach przy ε = 0,3 i ε = 1 oraz to, że korzysta tylko z przekazanego `rng`;
- `ucb1`: wartości z przykładu rozwiązanego przy domyślnym *c* i przy *c* = 0,5, przypadki *c* = 0 i bardzo dużego *c*, przypadki, w których *t* musi być sumą liczb przyjazdów, pierwszeństwo nieodwiedzonych stacji i remisy;
- `run_bandit`: na stacjach o z góry zapisanych wynikach i ze strategią, która zapisuje, co dostaje, sprawdzają wybory, nagrody, oszacowania i liczby przyjazdów po każdym kroku, przekazywanie `rng`, stały krok i 0 kroków, a na stacjach z pakietu to, że Twoje `ucb1` (*c* = 0,5) w Twoim `run_bandit` jeździ na końcu głównie do najlepszej stacji w co najmniej 16 z 20 przebiegów;
- to, że funkcje nie zmieniają argumentów.

`task.py` nie importuje `introai.reinforcement.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/08_reinforcement_learning/01_bandits
```

Zacznij od `update_estimate`, potem napisz `epsilon_greedy` i `ucb1`, a na końcu `run_bandit`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego strategia zachłanna utyka i jak każda z pozostałych strategii temu zapobiega.
- Potrafisz wyjaśnić, dlaczego gwarancja logarytmicznego żalu nie wystarcza, żeby UCB1 wygrał po 1000 ładowaniach.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Dokładnej kolejności losowania.** Dwie poprawne wersje `epsilon_greedy` mogą losować w innej kolejności i przy tym samym ziarnie wybierać inne stacje. Testy sprawdzają częstości wyborów, a nie konkretne ciągi.
- **Jakości strategii poza jedną własnością.** Test sprawdza, że UCB1 w `run_bandit` znajduje najlepszą stację, ale nie mierzy żalu Twoich strategii. Żal porównujesz w eksperymentach.
- **Remisów w liczbach rzeczywistych.** Testy remisu używają oszacowań dokładnie równych. Przy wartościach różniących się o błąd zaokrąglenia decyduje arytmetyka zmiennoprzecinkowa.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, kiedy eksploracja się opłaca.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.reinforcement.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Jeden robot, tysiąc ładowań: które stacje wybiera i kiedy.
2. Zachłanny robot utyka: Twoje funkcje w 100 przebiegach i porównanie strategii w tysiącu przebiegów.
3. Żal po 1000 i 5000 ładowaniach.
4. Kolejka przy najlepszej stacji: średnia a stały krok.
5. Próbkowanie Thompsona z Twoim `run_bandit`.
6. Twoja kolej: inne szanse stacji albo inna strategia.

## Pytania kontrolne

1. W tysiącu przebiegów zachłanny robot w 43% kończy, jeżdżąc głównie do gorszej stacji niż najlepsza. Dlaczego, skoro zawsze wybiera stację, która dotąd wypadała najlepiej? Jak temu zapobiegają ε-zachłanny wybór i UCB1?
2. Po 1000 ładowaniach UCB1 ze stałą √2 ma średni łączny żal 79,5, a strategia zachłanna 68,5. Po 5000 ładowaniach jest odwrotnie: 185,5 wobec 329,2. Jak to pogodzić z tym, że UCB1 ma żal rosnący logarytmicznie? Co robi stała *c*? Jeśli robiłeś lekcję 3.8: czy tam jej wybór też miałby znaczenie?
3. Po 500 ładowaniach przy najlepszej stacji tworzy się kolejka. Robot ε-zachłanny z oszacowaniem średnią ma łączny żal 103,9, a ze stałym krokiem α = 0,1 tylko 67,5. Dlaczego? Kiedy stały krok byłby gorszym wyborem?
4. Próbkowanie Thompsona nie ma stałej do strojenia, a wypada prawie tak dobrze jak UCB1 z dobrze dobraną stałą. Skąd bierze się jego eksploracja? Czym jest „przekonanie” o stacji i jak zmienia się po przyjeździe?
5. Każde sprawdzenie gorszej stacji to 20 minut czekania prawdziwego robota. Kto w magazynie powinien decydować, ile eksploracji jest do przyjęcia? Kiedy robot mógłby przestać eksplorować i czym by to groziło?

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: update_estimate</summary>

Najpierw sprawdź `count`: jeśli jest mniejsze niż 1, zgłoś `ValueError`. Potem wybierz krok: `1 / count`, gdy `alpha is None`, w przeciwnym razie `alpha`. Zwróć `estimate + step * (reward - estimate)`.

</details>

<details>
<summary>Podpowiedź 2: epsilon_greedy i ucb1</summary>

Obie funkcje zaczynają tak samo: przejdź po `enumerate(counts)` i zwróć pierwszy numer stacji z licznikiem 0. W `epsilon_greedy` potem: jeśli `rng.random() < epsilon`, zwróć `rng.randrange(len(estimates))`. W `ucb1` policz `t = sum(counts)` i listę wartości `estimates[a] + c * math.sqrt(math.log(t) / counts[a])`. Najlepszą stację znajdź pętlą, która zmienia kandydata tylko przy wartości ściśle większej. Przy remisie zostaje wtedy niższy numer.

</details>

<details>
<summary>Podpowiedź 3: run_bandit</summary>

Zacznij od `estimates = [0.0] * len(stations)` i `counts = [0] * len(stations)`. W każdym kroku: `station = choose(estimates, counts, rng)`, `reward = stations.charge(station, rng)`, potem `counts[station] += 1`, a na końcu `estimates[station] = update_estimate(estimates[station], counts[station], reward, alpha)`. Kolejność ma znaczenie: licznik zwiększasz przed aktualizacją, bo `count` obejmuje nową nagrodę.

</details>

## Co zapamiętać

- W uczeniu ze wzmocnieniem agent nie dostaje etykiet, tylko nagrody za to, co sam wybrał. Musi więc godzić korzystanie z tego, co wie, ze sprawdzaniem tego, czego nie wie.
- Oszacowanie wartości akcji aktualizuje się wzorem: nowe = stare + krok · (nagroda − stare). Krok 1/*n* daje średnią, a stały krok α zapomina przeszłość.
- Strategia zachłanna utyka po pechowym początku. ε-zachłanna eksploruje na ślepo, UCB1 tam, gdzie niepewność jest duża, a próbkowanie Thompsona losuje z przekonań.
- Żal mierzy cenę niewiedzy. Gwarancja logarytmicznego żalu nie zwalnia z doboru stałych.
- Eksploracja kosztuje naprawdę. Ile jej dopuścić, to decyzja ludzi, nie algorytmu.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/08_reinforcement_learning/01_bandits/](../../../solutions/08_reinforcement_learning/01_bandits/).
- Lekcja 8.2 przechodzi od jednej decyzji do ciągu decyzji: robot w śliskiej hali uczy się dojeżdżać do doku z samych nagród, a ε-zachłanny wybór z tej lekcji wróci tam w Q-learningu.

## Bibliografia

- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, rozdz. 2 (wielorękie bandyty).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 17.3 (problemy bandytów).
- P. Auer, N. Cesa-Bianchi, P. Fischer, „Finite-time analysis of the multiarmed bandit problem”, *Machine Learning* 47, 2002, s. 235–256.
- T. L. Lai, H. Robbins, „Asymptotically efficient adaptive allocation rules”, *Advances in Applied Mathematics* 6(1), 1985, s. 4–22.
- W. R. Thompson, „On the likelihood that one unknown probability exceeds another in view of the evidence of two samples”, *Biometrika* 25(3/4), 1933, s. 285–294.
