[English](README.md) | **Polski**

# Lekcja 8.2 — MDP i Q-learning

**Core** · Wymagania: 8.1 Eksploracja i eksploatacja: wielorękie bandyty (zobacz [mapę kursu](../../../COURSE_MAP.pl.md)).

## Cele lekcji

Po tej lekcji:

- opiszesz problem decyzyjny Markowa (MDP): stany, akcje, model przejść, nagrody i współczynnik dyskontowania;
- policzysz zwrot epizodu i wyjaśnisz, czym są polityka, wartość stanu i wartość akcji;
- zaimplementujesz Q-learning, w którym robot uczy się dojeżdżać do doku w śliskiej hali wyłącznie z nagród;
- porównasz Q-learning z A* z modułu 2: kiedy wiedza o modelu wygrywa, a kiedy założenia modelu zawodzą;
- rozpoznasz, kiedy stan nie ma własności Markowa i dlaczego uczenie wtedy zawodzi.

## Problem

Po myciu podłoga w jednej z hal magazynu jest śliska, a wzdłuż ściany przy doku stoją kałuże. Robot wybiera kierunek jazdy, ale nie zawsze jedzie tam, gdzie chce. Czasem zsuwa się w bok. Wjazd w kałużę grozi zwarciem: robot staje, trzeba go odholować do serwisu, a to kosztuje tyle, co 50 ruchów. Najkrótsza droga do doku biegnie tuż przy kałużach.

A* z modułu 2 znalazłby tę najkrótszą drogę, ale zakłada, że robot jedzie dokładnie tam, gdzie chce. Robot nie zna też mapy kałuż ani tego, jak bardzo jest ślisko. Może natomiast jeździć w symulatorze hali, w którym po każdym ruchu dostaje nagrodę: −1 za ruch i −50 za zwarcie. Czy z samych nagród nauczy się jeździć lepiej niż A*?

## Intuicja

W lekcji 8.1 robot podejmował jedną decyzję naraz, a decyzja nie zmieniała sytuacji. W lekcji 6.3 też decydował raz. W hali każdy ruch zmienia miejsce, w którym robot podejmuje następną decyzję, a wartość ruchu zależy od tego, co da się zrobić dalej. Ruch w stronę doku przy samej wodzie jest dobry tylko wtedy, gdy następne ruchy nie skończą się zwarciem.

Agent i środowisko wyglądają tak samo jak w lekcji 1.2: agent wybiera akcję, a środowisko odpowiada nowym stanem. Teraz odpowiada też nagrodą. Agent nie dostaje instrukcji, którędy jechać. Ma tylko sumować nagrody i nauczyć się takiego wyboru akcji, przy którym ta suma jest jak największa.

## Problem decyzyjny Markowa

Formalnie taki świat to **problem decyzyjny Markowa** (*Markov decision process*, MDP). Składa się z:

- **stanów** *s*: w hali stanem jest pole, na którym stoi robot;
- **akcji** *a*: ruchy N, E, S, W;
- **modelu przejść** *P*(*s*′ | *s*, *a*): prawdopodobieństwa, że akcja *a* w stanie *s* prowadzi do stanu *s*′;
- **nagród** *R*(*s*, *a*, *s*′): w hali −1 za ruch, −3 za wjazd w strefę wolnego ruchu z modułu 2, −50 za wjazd w kałużę;
- **współczynnika dyskontowania** γ między 0 a 1: o tym niżej.

Przy poślizgu *p* robot jedzie w wybranym kierunku z prawdopodobieństwem 1 − 2*p*, a w każdą z dwóch stron prostopadłych z prawdopodobieństwem *p*. Przy *p* = 0,1 to rozkład 0,8 / 0,1 / 0,1 ze świata 4 × 3 z podręcznika AIMA. Ruch w ścianę zostawia robota w miejscu i kosztuje 1. Dok i kałuże są **stanami końcowymi**: tam epizod, czyli jeden przejazd, się kończy.

## Polityka, zwrot i wartość

**Polityka** π mówi, jaką akcję agent wybiera w każdym stanie: π(*s*) = *a*. W hali polityka to strzałka w każdym polu. To więcej niż trasa z A*: trasa mówi, co robić na jednej drodze, a polityka także w każdym polu, na które robot może się zsunąć.

**Zwrot** epizodu to suma nagród, w której nagroda po *t* krokach jest mnożona przez γ<sup>*t*</sup>:

$$G = r_0 + \gamma\, r_1 + \gamma^2 r_2 + \dots = \sum_{t} \gamma^t r_t.$$

<!-- generated:return-table example=return_worked lang=pl -->
Nagrody w kolejnych krokach epizodu: −1, −1, −3, −1. Współczynniki dyskontowania: γ = 1 i γ = 0,9.

| Krok *t* | Nagroda *r*ₜ | γᵗ, γ = 0,9 | γᵗ · *r*ₜ |
|---|---|---|---|
| 0 | −1 | 1 | −1 |
| 1 | −1 | 0,9 | −0,9 |
| 2 | −3 | 0,81 | −2,43 |
| 3 | −1 | 0,729 | −0,729 |

Zwrot to suma tych składników: przy γ = 1 *G* = −1 − 1 − 3 − 1 = −6, a przy γ = 0,9 *G* = −1 − 0,9 − 2,43 − 0,729 = −5,059.
<!-- /generated -->

Przy γ = 1 zwrot to zwykła suma nagród, a w hali to minus koszt przejazdu. Przy γ < 1 dalekie nagrody liczą się mniej, a zwrot jest skończony nawet wtedy, gdy agent działa bez końca. W zadaniach z dojazdem do doku bierzemy γ = 1, bo każdy przejazd się kończy: w doku, w kałuży albo po limicie kroków. W lekcji 8.4 wrócimy do γ < 1.

**Wartość stanu** *V*<sup>π</sup>(*s*) to oczekiwany zwrot, gdy agent startuje z *s* i postępuje według π. **Wartość akcji** *Q*<sup>π</sup>(*s*, *a*) to oczekiwany zwrot, gdy agent w *s* wybierze *a*, a potem postępuje według π. Najlepsza możliwa wartość akcji, *Q*\*(*s*, *a*), spełnia **równanie Bellmana**:

$$Q^*(s, a) = \sum_{s'} P(s' \mid s, a)\,\Bigl[R(s, a, s') + \gamma \max_{a'} Q^*(s', a')\Bigr].$$

Słowami: wartość akcji to oczekiwana nagroda za ten ruch plus wartość najlepszego dalszego postępowania w miejscu, w którym robot wyląduje. W stanie końcowym nie ma dalszego postępowania, więc ten człon wynosi 0. Gdy agent zna *Q*\*, najlepsza polityka jest prosta: w każdym stanie wybierz akcję o największej wartości *Q*\*(*s*, *a*). Taką politykę nazywamy **zachłanną** względem *Q*.

## Własność Markowa

Model przejść zależy tylko od bieżącego stanu i akcji, a nie od tego, jak agent do stanu doszedł. To **własność Markowa**: stan zawiera wszystko, co ważne dla przyszłości. W hali wystarczy pole, bo poślizg i kałuże nie zależą od wcześniejszych ruchów.

Nie zawsze jest tak łatwo. W świecie paczek z lekcji 1.2 samo pole robota nie mówi, które paczki już zebrał. Na tym samym polu robot raz powinien jechać po paczkę, a raz do następnej, bo tej już nie ma. Stan musi wtedy zawierać pole i zbiór paczek, które jeszcze leżą. To znowu kwestia reprezentacji, tak jak w module 2. Eksperyment 4 pokazuje, co się dzieje, gdy stan nie ma własności Markowa.

## Q-learning

Gdyby robot znał model przejść, mógłby wyliczyć *Q*\* z równania Bellmana. Tak robi iteracja wartości z opcjonalnej lekcji 8.3. Robot w hali modelu nie zna. **Q-learning** (Watkins, 1989) uczy się *Q*\* wprost z doświadczenia. Robot trzyma tabelę wartości *Q*(*s*, *a*). Po każdym kroku, w którym z *s* wykonał *a*, dostał *r* i trafił do *s*′, poprawia jedną komórkę:

$$\text{cel} = r + \gamma \max_{a'} Q(s', a'), \qquad Q(s, a) \leftarrow Q(s, a) + \alpha\,\bigl(\text{cel} - Q(s, a)\bigr).$$

Gdy epizod skończył się w *s*′, cel to samo *r*. To ten sam schemat co w lekcji 8.1: nowe = stare + krok · (cel − stare). Tym razem cel nie jest jednak samą nagrodą. To nagroda plus to, co robot dziś sądzi o dalszej drodze. Q-learning poprawia więc jedno oszacowanie przy pomocy innych oszacowań. Ta metoda nazywa się **uczeniem różnic czasowych** (*temporal-difference learning*). Jedno przejście zmienia jedną komórkę tabeli, ale z czasem dobre i złe wieści rozchodzą się od doku i kałuż na całą halę.

<!-- generated:q-update example=q_update_worked lang=pl -->
Robot w stanie *s* wybrał akcję N; w tabeli *Q*(*s*, N) = −4. Wartości następnego stanu *s*′: N: −3; E: −2,5; S: −5; W: −4. Krok uczenia α = 0,5. Współczynnik dyskontowania γ = 1.

Cel to *r* + γ · max *Q*(*s*′, ·), a gdy epizod się kończy, samo *r*. Nowa wartość to *Q*(*s*, *a*) + α · (cel − *Q*(*s*, *a*)).

| Przejście | Nagroda *r* | Koniec epizodu? | max *Q*(*s*′, ·) | Cel | Różnica | Nowa wartość *Q*(*s*, N) |
|---|---|---|---|---|---|---|
| 1 | −1 | nie | −2,5 | −1 + 1 · (−2,5) = −3,5 | −3,5 − (−4) = 0,5 | −4 + 0,5 · 0,5 = −3,75 |
| 2 | −50 | tak | nie liczy się | −50 | −50 − (−4) = −46 | −4 + 0,5 · (−46) = −27 |
<!-- /generated -->

Robot musi też wybierać akcje w czasie nauki. Wybiera je ε-zachłannie, jak w lekcji 8.1: z prawdopodobieństwem ε losuje akcję, a w przeciwnym razie bierze akcję zachłanną względem obecnej tabeli. Brakujące wpisy tabeli liczą się jako 0. W hali każda prawdziwa wartość jest ujemna, więc zero to **optymistyczna wartość początkowa** z lekcji 8.1. Nieznana akcja wydaje się lepsza niż każda sprawdzona, więc robot sam z siebie próbuje nowych ruchów, nawet przy ε = 0.

Watkins i Dayan (1992) udowodnili, że Q-learning zbiega do *Q*\*, jeśli każda para (stan, akcja) jest próbowana nieskończenie wiele razy, a krok α odpowiednio maleje. W praktyce wystarcza zwykle stały mały krok i dość dużo epizodów. Ciekawe jest to, że robot uczy się wartości najlepszego postępowania, choć sam czasem eksploruje. Dlatego Q-learning nazywa się metodą **poza polityką** (*off-policy*). Pokrewna metoda SARSA uczy się wartości tego, co robot naprawdę robi, razem z eksploracją. W tej lekcji tylko ją wspominamy.

Na końcu nauki polityką robota jest akcja zachłanna w każdym polu:

<!-- generated:policy-grid example=policy_worked lang=pl -->
Mapa (`R` to start, `D` dok):

```text
####
#R.#
#.D#
####
```

Wartości *Q* po nauce:

| Pole | N | E | S | W | Akcja zachłanna |
|---|---|---|---|---|---|
| (1, 1) | −2,2 | −2 | −2 | −2,3 | E |
| (1, 2) | −2,1 | −2 | −1 | −2,2 | S |
| (2, 1) | −2 | −1 | −2,1 | −2,1 | E |

W polu (1, 1) remis E i S: wybieramy E, bo jest wcześniej w kolejności N, E, S, W.

Polityka zachłanna na mapie:

```text
####
#→↓#
#→D#
####
```
<!-- /generated -->

## Pseudokod

```text
function GREEDY-ACTION(Q, s, actions) returns an action
    return the action a in actions with the highest Q[s, a]   ▷ missing entries are 0;
                                                              ▷ a tie: the first in actions

function Q-UPDATE(Q, s, a, r, s′, done, α, γ, actions) returns a number
    if done then target ← r
    else target ← r + γ × max over a′ in actions of Q[s′, a′]
    return Q[s, a] + α × (target − Q[s, a])                    ▷ Q itself is not changed

function Q-LEARNING(env, episodes, α, γ, ε, rng, max-steps) returns Q, totals
    Q ← an empty table; totals ← an empty list
    repeat episodes times
        s ← env.reset(); total ← 0
        repeat at most max-steps times
            if rng.random() < ε then a ← rng.choice(env.actions)
            else a ← GREEDY-ACTION(Q, s, env.actions)
            s′, r, done ← env.step(a, rng)
            Q[s, a] ← Q-UPDATE(Q, s, a, r, s′, done, α, γ, env.actions)
            total ← total + r                                 ▷ a plain sum, no discounting
            s ← s′
            if done then stop this episode
        append total to totals
    return Q, totals
```

Epizod przerwany po `max-steps` krokach nie skończył się w stanie końcowym, więc ostatnia aktualizacja nadal korzysta z wartości następnego stanu.

## Q-learning a A*

| | A* (moduł 2) | Q-learning |
|---|---|---|
| Co wie o świecie | zna mapę i skutki ruchów | nic: tylko nagrody z własnych przejazdów |
| Co daje | jedną trasę ze startu | politykę dla każdego pola |
| Koszt | rozwinięte węzły, bez jeżdżenia | tysiące kroków doświadczenia |
| Świat bez poślizgu | optymalny, bardzo szybko | ta sama trasa, ale dużo drożej |
| Świat z poślizgiem | zakłada, że go nie ma | uczy się jeździć z dala od wody |

A* nie jest „gorszy”. Jest optymalny dla modelu, który zakłada. Gdy model jest dobry, wiedza wygrywa z doświadczeniem: na mapie `depot` A* rozwija 124 węzły, a Q-learning potrzebuje kilkudziesięciu tysięcy kroków, żeby dojść do tej samej trasy. Gdy model jest zły, A* planuje trasę, której nie da się przejechać tak, jak zakłada. Q-learning nie zakłada nic i dlatego radzi sobie z poślizgiem, choć nikt mu o nim nie powiedział.

Tysiące kroków doświadczenia to też powód, dla którego roboty uczy się w symulatorze, a nie na prawdziwej hali. Każde zwarcie w symulatorze kosztuje tylko liczbę. Symulator musi jednak być wierny. Robot nauczony w symulatorze bez kałuż nie będzie ich omijał w prawdziwej hali.

## Ograniczenia

- **Tabela rośnie ze stanami.** W hali jest 30 stanów, ale w świecie paczek z sześcioma paczkami jest ich ok. 7000, a z każdą paczką ich liczba się podwaja. To ta sama eksplozja przestrzeni stanów co w lekcji 2.5.
- **Rzadko odwiedzane stany.** Tabela uczy się tylko tam, gdzie robot bywa. W polach, do których rzadko trafia, polityka może być zła, nawet gdy na typowej drodze jest dobra.
- **Głębokie uczenie ze wzmocnieniem.** Duże problemy zastępują tabelę siecią neuronową z lekcji 7.3, która przybliża *Q*(*s*, *a*) dla stanów, których nie było w nauce (DQN, Mnih i in., 2015). AlphaGo łączy takie sieci z przeszukiwaniem drzewa z lekcji 3.8. Neuroewolucja z lekcji 7.7 to jeszcze inna droga. W tym kursie omawiamy je tylko słownie.
- **Nagroda to specyfikacja.** Robot optymalizuje dokładnie to, co mu policzono, a nie to, czego chcieliśmy. Opcjonalna lekcja 8.4 pokazuje, co się dzieje, gdy nagroda jest źle dobrana.

## Prześledź ręcznie

Przykłady rozwiązane są w tekście wyżej: zwrot epizodu, jedna aktualizacja Q-learningu i polityka zachłanna z tabeli *Q*.

### Twoja kolej

**1. Zwrot.** Epizod, który kończy się w kałuży:

<!-- generated:return-table example=return_exercise lang=pl show=inputs -->
Nagrody w kolejnych krokach epizodu: −1, −3, −1, −1, −50. Współczynniki dyskontowania: γ = 1 i γ = 0,9.
<!-- /generated -->

**2. Aktualizacja.** Dwa możliwe przejścia z tego samego stanu i tej samej tabeli: zwykły ruch i poślizg w kałużę. Każde liczysz osobno, od tej samej wartości *Q*(*s*, E):

<!-- generated:q-update example=q_update_exercise lang=pl show=inputs -->
Robot w stanie *s* wybrał akcję E; w tabeli *Q*(*s*, E) = −6. Wartości następnego stanu *s*′: N: −4,5; E: −5; S: −7; W: −6,5. Krok uczenia α = 0,5. Współczynnik dyskontowania γ = 1.

| Przejście | Nagroda *r* | Koniec epizodu? |
|---|---|---|
| 1 | −1 | nie |
| 2 | −50 | tak |
<!-- /generated -->

**3. Polityka.** Mała hala z kałużą i tabela *Q* po nauce:

<!-- generated:policy-grid example=policy_exercise lang=pl show=inputs -->
Mapa (`R` to start, `D` dok, `W` kałuża):

```text
#####
#R..#
#.WD#
#####
```

Wartości *Q* po nauce:

| Pole | N | E | S | W |
|---|---|---|---|---|
| (1, 1) | −4 | −3,1 | −3,1 | −4,2 |
| (1, 2) | −3,1 | −2 | −27,5 | −4,1 |
| (1, 3) | −2,9 | −2 | −1 | −3 |
| (2, 1) | −4 | −26 | −5,1 | −5 |
<!-- /generated -->

Wpisz w `task.py`:

- `RETURN_1` i `RETURN_09`: zwrot epizodu z punktu 1 przy γ = 1 i γ = 0,9;
- `TARGET` i `NEW_Q`: cel i nową wartość *Q*(*s*, E) po zwykłym ruchu z punktu 2;
- `TARGET_SPLASH` i `NEW_Q_SPLASH`: cel i nową wartość *Q*(*s*, E) po poślizgu w kałużę, liczone od tej samej tabeli;
- `POLICY`: akcję zachłanną w każdym z czterech pól tabeli z punktu 3, jako słownik {(wiersz, kolumna): akcja}.

## Własności

| | Q-learning z tabelą |
|---|---|
| Czego potrzebuje | tylko przejść (*s*, *a*, *r*, *s*′) z własnych przejazdów; modelu nie |
| Co daje | tabelę *Q* i politykę zachłanną dla każdego odwiedzanego stanu |
| Gwarancja | zbieżność do *Q*\*, gdy każda para (stan, akcja) jest próbowana bez końca, a krok maleje |
| Koszt | dużo kroków doświadczenia; pamięć: jedna liczba na parę (stan, akcja) |
| Eksploracja | ε-zachłanna i optymistyczne wartości początkowe |
| Wymaga | stanu z własnością Markowa |

## Częste błędy

1. **Remis dla ostatniej akcji.** `greedy_action` przy równych wartościach wybiera ostatnią z równych akcji, a nie pierwszą w kolejności `actions`.
2. **Przyszłość po końcu.** `q_update` dodaje γ · max *Q*(*s*′, ·) także wtedy, gdy epizod się skończył. Kałuża czy dok nie mają przyszłości, a wartości zapisane dla tego pola nie powinny niczego zmieniać.
3. **Ta sama akcja w następnym stanie.** `q_update` bierze *Q*(*s*′, *a*), czyli wartość tej samej akcji w następnym stanie, zamiast najlepszej. Robot uczy się wtedy wartości jazdy cały czas w jednym kierunku.
4. **Cel zamiast kroku w jego stronę.** `q_update` zwraca cel i pomija α. W śliskiej hali jedno pechowe przejście zastępuje wtedy całą dotychczasową wiedzę o polu.
5. **Sumy z dyskontowaniem.** `q_learning` zwraca zdyskontowane sumy nagród zamiast zwykłych. Przy γ < 1 krzywe uczenia nie pokazują wtedy kosztu przejazdu.
6. **Epizod bez limitu.** `q_learning` kończy epizod tylko w stanie końcowym. Robot, który na początku nauki krąży albo stoi przy ścianie, może jeździć bez końca.
7. **Limit kroków jako koniec świata.** `q_learning` przekazuje do `q_update` koniec epizodu także wtedy, gdy epizod przerwano po `max_steps` krokach. Taki epizod nie skończył się w doku ani w kałuży, więc robot uczy się, że pole, w którym zabrakło kroków, nie ma przyszłości.
8. **Akcje wpisane na sztywno.** `q_learning` używa akcji N, E, S, W z hali zamiast `env.actions`. W świecie paczek robot nie wybierze wtedy nigdy `PICK`.
9. **Brak eksploracji.** `q_learning` zawsze wybiera akcję zachłanną i pomija ε.
10. **Losowość z modułu `random`.** Akcje są losowane funkcjami `random.random` i `random.choice` zamiast metodami `rng`. Przebieg z tym samym ziarnem daje wtedy za każdym razem co innego.

Testy lekcji wykrywają każdy z tych błędów.

## Zadanie

### Część A: ręcznie

Wypełnij w `task.py` stałe z sekcji „Twoja kolej”. Liczby zaokrąglij do trzech miejsc po przecinku i zapisz z kropką dziesiętną. Politykę zapisz jako słownik, np. `{(5, 2): "W", (6, 2): "N"}`. Testy porównują politykę dokładnie, a liczby z błędem do 0,002.

### Część B: implementacja

Zaimplementuj w `task.py` trzy funkcje według pseudokodu:

- `greedy_action(q, state, actions)`: akcja o największej wartości *Q*(*state*, ·). Przy remisie wygrywa pierwsza w `actions`;
- `q_update(q, state, action, reward, next_state, done, alpha, gamma, actions)`: nowa wartość *Q*(*state*, *action*) po jednym kroku. Funkcja jej nie zapisuje, tylko ją zwraca;
- `q_learning(env, episodes, alpha, gamma, epsilon, rng, max_steps)`: para (tabela *Q*, lista sum nagród kolejnych epizodów).

Tabela *Q* to słownik {(stan, akcja): wartość}, a brakujący wpis liczy się jako 0,0 (`q.get((state, action), 0.0)`). Środowisko ma krotkę akcji `env.actions` oraz metody `env.reset()`, która zwraca stan startowy, i `env.step(action, rng)`, która zwraca (następny stan, nagroda, czy koniec). Hala z pakietu i świat paczek mają taki właśnie interfejs. Cała losowość pochodzi z przekazanego `rng`, a `q_learning` przekazuje go także do `env.step`. Żadna funkcja nie zmienia tabeli, którą dostaje.

Testy sprawdzają:

- `greedy_action`: wybór najwyższej wartości (najmniej ujemnej), brakujące wpisy jako 0,0 i remisy w dwóch różnych kolejnościach akcji;
- `q_update`: liczby z przykładu rozwiązanego, cel po końcu epizodu, γ, brakujące wpisy, α = 1 i maksimum tylko po podanych akcjach;
- `q_learning` z ε = 0 na mapie `small` po 1, 3 i 10 epizodach, przy γ = 1 i γ = 0,9: bez eksploracji przebieg nie zależy od losowania, więc tabela i sumy nagród muszą być takie same jak w wersji wzorcowej;
- `q_learning` z ε = 0 na mapie `small` z limitem 8 kroków: epizod przerwany po `max_steps` krokach nie jest końcem, więc tabela musi być taka sama jak w wersji wzorcowej;
- `q_learning` w środowiskach testowych: dokładnie `max_steps` kroków w świecie bez końca, jeden `reset` na epizod, koniec epizodu po `done`, sumy bez dyskontowania, częstości akcji przy ε = 1 i ε = 0,2, akcje środowiska o innych nazwach niż N, E, S, W oraz to, że korzysta tylko z przekazanego `rng`;
- naukę: po 400 epizodach na mapie `small` zachłanna trasa z `R` kosztuje 6, tyle co z A*, a po 1000 epizodach w śliskiej hali oczekiwany koszt zachłannej polityki to najwyżej 20, wobec 32,06 robota z A*, w co najmniej dwóch z trzech przebiegów (poprawna implementacja raz na kilkaset przebiegów trafia na pechowy);
- to, że funkcje nie zmieniają tabeli, którą dostają.

`task.py` nie importuje `introai.reinforcement.reference`.

### Jak sprawdzić

Z głównego katalogu repozytorium:

```bash
uv run pytest modules/08_reinforcement_learning/02_q_learning
```

Zacznij od `greedy_action` i `q_update`, a potem napisz `q_learning`.

### Kryteria akceptacji

- Wszystkie testy lekcji przechodzą.
- Potrafisz wyjaśnić, dlaczego na mapie bez poślizgu A* wygrywa z Q-learningiem, a w śliskiej hali przegrywa.
- Potrafisz wyjaśnić, dlaczego w świecie paczek samo pole nie wystarcza jako stan.
- Potrafisz odpowiedzieć na pytania kontrolne, zanim zajrzysz do odpowiedzi.

## Czego testy nie sprawdzają

- **Dokładnej kolejności losowania przy ε > 0.** Dwie poprawne implementacje mogą losować w innej kolejności i nauczyć się trochę innych tabel. Testy sprawdzają je dokładnie tylko przy ε = 0, a przy ε > 0 sprawdzają własności: częstości akcji i to, czego robot się nauczył.
- **Jakości nauki w każdym ustawieniu.** Testy sprawdzają dwa ustawienia parametrów. Jak α, ε i liczba epizodów wpływają na naukę, badasz w eksperymentach.
- **Rzadko odwiedzanych pól.** Test śliskiej hali ocenia oczekiwany koszt przejazdu ze startu. Pola, do których robot prawie nie trafia, mogą mieć złą politykę.
- **Zrozumienia.** Przechodzące testy nie dowodzą, że umiesz wyjaśnić, czym różni się planowanie z modelem od uczenia bez modelu.
- **Obejścia zakazu importu.** Test wykrywa zwykły import `introai.reinforcement.reference`, ale nie każdą sztuczkę.

## Eksperymenty

Otwórz [experiments.pl.ipynb](experiments.pl.ipynb). Przed każdym eksperymentem zapisz swoje przewidywanie, a potem je sprawdź:

1. Q-learning a A* na mapach bez poślizgu: ta sama trasa, ale za jaką cenę.
2. Śliska hala: robot z A*, Twój Q-learning i najlepsza możliwa polityka.
3. Koszt eksploracji przy trzech wartościach ε.
4. Świat paczek: stan z paczkami a samo pole oraz sześć paczek na mapie `depot`.
5. Twoja kolej: poślizg, α, ε i liczba epizodów.

## Pytania kontrolne

1. Na mapie `depot` A* rozwija 124 węzły, a Q-learning potrzebuje ok. 27 000 kroków, żeby dojść do tej samej trasy o koszcie 38. Po co więc Q-learning? W jakiej sytuacji robot nie mógłby użyć A*?
2. W hali z poślizgiem 0,1 robot, który planuje A* z każdego pola, ma oczekiwany koszt przejazdu 32,06, a polityka z Q-learningu 15,32. Co dokładnie zakłada A* i co tutaj przestaje być prawdą? Którędy jeździ robot po nauce i dlaczego?
3. Przy ε = 0,1 robot w ostatnich 200 epizodach nauki płaci średnio 20,27 za przejazd, a jego polityka zachłanna kosztuje 15,32. Przy ε = 0,2 płaci 24,75. Skąd ta różnica? Co by to znaczyło, gdyby robot uczył się na prawdziwej hali, a nie w symulatorze?
4. W świecie paczek robot, którego stanem jest samo pole, przez 200 kroków nie zbiera ani jednej paczki. Robot, którego stan zawiera też paczki, które jeszcze leżą, zbiera wszystkie trzy z najlepszym możliwym wynikiem 19. Dlaczego? Co jeszcze, poza zebranymi paczkami, mogłoby łamać własność Markowa w prawdziwym magazynie?
5. W hali bierzemy γ = 1 i limit kroków. Co by się zmieniło przy γ = 0,9 dla doku odległego o 38 ruchów? Porównaj zwrot dojazdu (38 nagród −1) ze zwrotem jazdy bez końca (nieskończenie wiele nagród −1).

## Jeśli utkniesz

<details>
<summary>Podpowiedź 1: greedy_action</summary>

Zacznij od `best = actions[0]`. Dla każdej kolejnej akcji porównaj `q.get((state, action), 0.0)` z `q.get((state, best), 0.0)` i zmień `best` tylko wtedy, gdy nowa wartość jest ściśle większa. Przy remisie zostaje wtedy akcja wcześniejsza.

</details>

<details>
<summary>Podpowiedź 2: q_update</summary>

`old = q.get((state, action), 0.0)`. Gdy `done`, cel to `reward`. W przeciwnym razie cel to `reward + gamma * max(q.get((next_state, a), 0.0) for a in actions)`. Zwróć `old + alpha * (target - old)` i niczego nie zapisuj w `q`.

</details>

<details>
<summary>Podpowiedź 3: q_learning</summary>

Zacznij od `q = {}` i `totals = []`. Epizod: `state = env.reset()`, `total = 0.0`, a potem pętla `for _ in range(max_steps):`. W pętli wybierz akcję (`rng.random() < epsilon`, a wtedy `rng.choice(env.actions)`, w przeciwnym razie `greedy_action`), zrób krok `next_state, reward, done = env.step(action, rng)`, zapisz `q[(state, action)] = q_update(...)`, dodaj `reward` do `total`, ustaw `state = next_state` i przerwij pętlę, gdy `done`. Po pętli dopisz `total` do `totals`.

</details>

## Co zapamiętać

- MDP opisuje świat stanami, akcjami, modelem przejść, nagrodami i współczynnikiem dyskontowania. Polityka mówi, co robić w każdym stanie.
- Równanie Bellmana wiąże wartość akcji z nagrodą za ruch i wartością najlepszego dalszego postępowania. Q-learning uczy się tej wartości z doświadczenia, bez modelu.
- Aktualizacja to nowe = stare + α · (cel − stare), gdzie cel to *r* + γ · max *Q*(*s*′, ·), a na końcu epizodu samo *r*.
- Planowanie z modelem (A*) jest szybkie i optymalne, gdy model jest dobry. Uczenie bez modelu płaci doświadczeniem, ale nie zależy od błędnych założeń.
- Stan musi mieć własność Markowa. Gdy jej nie ma, uczenie zawodzi niezależnie od liczby epizodów.

## Co dalej

- Po własnej próbie porównaj się z rozwiązaniem i odpowiedziami w [solutions/08_reinforcement_learning/02_q_learning/](../../../solutions/08_reinforcement_learning/02_q_learning/).
- Opcjonalne lekcje modułu 8: [8.3](../03_value_iteration/README.pl.md) liczy najlepszą politykę iteracją wartości, gdy model poślizgu jest znany, a [8.4](../04_reward_shaping/README.pl.md) pokazuje, jak źle dobrana nagroda prowadzi robota do zachowań, których nikt nie chciał.

## Bibliografia

- R. S. Sutton, A. G. Barto, *Reinforcement Learning: An Introduction*, 2nd ed., MIT Press, 2018, rozdz. 3 (MDP) i 6.5 (Q-learning).
- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, rozdz. 17.1 (sekwencyjne problemy decyzyjne) i 22.3 (aktywne uczenie ze wzmocnieniem, w tym Q-learning).
- C. J. C. H. Watkins, *Learning from Delayed Rewards*, praca doktorska, University of Cambridge, 1989.
- R. Bellman, *Dynamic Programming*, Princeton University Press, 1957.
- C. J. C. H. Watkins, P. Dayan, „Q-learning”, *Machine Learning* 8, 1992, s. 279–292.
- V. Mnih i in., „Human-level control through deep reinforcement learning”, *Nature* 518, 2015, s. 529–533.
