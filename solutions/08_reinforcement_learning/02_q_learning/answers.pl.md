[English](answers.md) | **Polski**

# Lekcja 8.2 — odpowiedzi

Zajrzyj tutaj dopiero po własnej próbie. Treść zadań znajdziesz w [lekcji](../../../modules/08_reinforcement_learning/02_q_learning/README.pl.md).

## Część A

```python
RETURN_1 = -56.0
RETURN_09 = -38.044

TARGET = -5.5
NEW_Q = -5.75
TARGET_SPLASH = -50.0
NEW_Q_SPLASH = -28.0

POLICY = {(1, 1): "E", (1, 2): "E", (1, 3): "S", (2, 1): "N"}
```

### 1. Zwrot

<!-- generated:return-table example=return_exercise lang=pl -->
Nagrody w kolejnych krokach epizodu: −1, −3, −1, −1, −50. Współczynniki dyskontowania: γ = 1 i γ = 0,9.

| Krok *t* | Nagroda *r*ₜ | γᵗ, γ = 0,9 | γᵗ · *r*ₜ |
|---|---|---|---|
| 0 | −1 | 1 | −1 |
| 1 | −3 | 0,9 | −2,7 |
| 2 | −1 | 0,81 | −0,81 |
| 3 | −1 | 0,729 | −0,729 |
| 4 | −50 | 0,6561 | −32,805 |

Zwrot to suma tych składników: przy γ = 1 *G* = −1 − 3 − 1 − 1 − 50 = −56, a przy γ = 0,9 *G* = −1 − 2,7 − 0,81 − 0,729 − 32,805 = −38,044.
<!-- /generated -->

Przy γ = 0,9 zwarcie po czterech ruchach waży tylko 0,9<sup>4</sup> ≈ 0,66 swojej wartości. Dlatego agent z małym γ chętniej ryzykuje kary, które przyjdą później.

### 2. Aktualizacja

<!-- generated:q-update example=q_update_exercise lang=pl -->
Robot w stanie *s* wybrał akcję E; w tabeli *Q*(*s*, E) = −6. Wartości następnego stanu *s*′: N: −4,5; E: −5; S: −7; W: −6,5. Krok uczenia α = 0,5. Współczynnik dyskontowania γ = 1.

Cel to *r* + γ · max *Q*(*s*′, ·), a gdy epizod się kończy, samo *r*. Nowa wartość to *Q*(*s*, *a*) + α · (cel − *Q*(*s*, *a*)).

| Przejście | Nagroda *r* | Koniec epizodu? | max *Q*(*s*′, ·) | Cel | Różnica | Nowa wartość *Q*(*s*, E) |
|---|---|---|---|---|---|---|
| 1 | −1 | nie | −4,5 | −1 + 1 · (−4,5) = −5,5 | −5,5 − (−6) = 0,5 | −6 + 0,5 · 0,5 = −5,75 |
| 2 | −50 | tak | nie liczy się | −50 | −50 − (−6) = −44 | −6 + 0,5 · (−44) = −28 |
<!-- /generated -->

Najlepsza akcja następnego stanu to N (−4,5), a nie E, którą robot wykonał. Cel bierze maksimum, a nie wartość tej samej akcji. Jeden poślizg w kałużę zmienia *Q*(*s*, E) z −6 na −28. To duży skok, bo α = 0,5. Przy mniejszym α skok byłby mniejszy, a wartość z czasem zbliżałaby się do średniej z wielu przejazdów, zwykłych i pechowych.

### 3. Polityka

<!-- generated:policy-grid example=policy_exercise lang=pl -->
Mapa (`R` to start, `D` dok, `W` kałuża):

```text
#####
#R..#
#.WD#
#####
```

Wartości *Q* po nauce:

| Pole | N | E | S | W | Akcja zachłanna |
|---|---|---|---|---|---|
| (1, 1) | −4 | −3,1 | −3,1 | −4,2 | E |
| (1, 2) | −3,1 | −2 | −27,5 | −4,1 | E |
| (1, 3) | −2,9 | −2 | −1 | −3 | S |
| (2, 1) | −4 | −26 | −5,1 | −5 | N |

W polu (1, 1) remis E i S: wybieramy E, bo jest wcześniej w kolejności N, E, S, W.

Polityka zachłanna na mapie:

```text
#####
#→→↓#
#↑WD#
#####
```
<!-- /generated -->

Pułapki są dwie. Wartość −27,5 w polu (1, 2) ma największą wartość bezwzględną, ale jest najgorsza, bo prowadzi do kałuży. Wybieramy największą wartość, czyli najmniej ujemną. Druga pułapka to remis w polu (1, 1), który rozstrzyga kolejność N, E, S, W.

## Część B

Rozwiązanie wzorcowe idzie za pseudokodem lekcji. `greedy_action` przechodzi po akcjach i zmienia kandydata tylko przy wartości ściśle większej. `q_update` czyta tabelę przez `q.get(..., 0.0)` i niczego w niej nie zapisuje. `q_learning` zapisuje wynik `q_update` w swojej tabeli po każdym kroku, a epizod kończy po `done` albo po `max_steps` krokach.

Alternatywy:

- [greedy_with_max_key.py](alternatives/greedy_with_max_key.py) szuka akcji funkcją `max` z kluczem. `max` zwraca pierwszą z równych akcji, więc reguła remisu się nie zmienia;
- [q_learning_with_nested_tables.py](alternatives/q_learning_with_nested_tables.py) trzyma w środku tabelę zagnieżdżoną stan → {akcja: wartość} i spłaszcza ją na końcu. Daje te same wartości, a zapisuje też zera dla akcji jeszcze niewypróbowanych.

## Pytania kontrolne

### 1. Po co Q-learning, skoro A* jest szybszy

A* potrzebuje modelu: mapy i dokładnych skutków ruchów. Gdy model jest dobry, A* wygrywa ogromnie, bo zamiast jeździć tylko liczy. Q-learning przydaje się, gdy modelu nie ma albo nie da się mu ufać: robot nie zna mapy, skutki ruchów są losowe (poślizg) albo nikt ich nie zmierzył. Daje też politykę dla każdego pola, a nie jedną trasę. Robot, który zsunie się z trasy, wie, co robić dalej. Ceną jest doświadczenie, dlatego uczy się go w symulatorze.

Dobra odpowiedź zawiera:

- warunek A*: znany i dokładny model;
- sytuacje bez modelu albo z modelem losowym i różnicę między trasą a polityką.

### 2. Dlaczego robot z A* przegrywa w śliskiej hali

A* zakłada, że ruch zawsze prowadzi tam, gdzie robot chce. Najkrótsza droga biegnie więc wzdłuż kałuż, a przy poślizgu 0,1 każdy ruch na wschód ma szansę 0,1 na zsunięcie się w wodę, czyli na zwarcie za 50. Robot planuje A* od nowa z każdego pola. Po zsunięciu się w górę jedzie dalej rzędem wyżej, ale gdy zsunie się w dół, znowu jest przy wodzie, a stamtąd A* znów prowadzi go wzdłuż kałuż. Już start leży przy wodzie: z pola `R` oczekiwany koszt wynosi 32,1, a z pola nad nim 20,8. Po nauce robot najpierw odjeżdża od wody na środkowy rząd, jedzie nim pod dok i zjeżdża dopiero na końcu. Droga jest dłuższa o dwa ruchy, ale prawie nie grozi zwarciem. Robot nie wie o poślizgu, ale zwarcia przy wodzie obniżyły wartości *Q* ruchów wzdłuż kałuż.

Dobra odpowiedź zawiera:

- założenie deterministycznych ruchów w A* i koszt zwarcia przy drodze wzdłuż wody;
- politykę po nauce (odsunięcie od wody) i to, że wynika ona z nagród, a nie z wiedzy o poślizgu.

### 3. Koszt eksploracji

W czasie nauki robot w ε przypadków wybiera akcję losowo. Czasem jedzie wtedy w stronę wody albo wraca, a przejazd się wydłuża. Polityka zachłanna, którą robot zna na końcu, nie eksploruje, więc jest tańsza. Większe ε daje więcej losowych ruchów i większy koszt w czasie nauki (17,62 przy ε = 0,05, 20,27 przy 0,1 i 24,75 przy 0,2), choć na końcu wszystkie trzy przebiegi znalazły tę samą politykę. Na prawdziwej hali każdy losowy ruch przy wodzie to ryzyko prawdziwego zwarcia i prawdziwego przestoju. Dlatego uczy się w symulatorze, a na prawdziwym robocie eksplorację ogranicza się albo wyłącza.

Dobra odpowiedź zawiera:

- różnicę między kosztem w czasie nauki (z eksploracją) a kosztem nauczonej polityki;
- konsekwencję dla uczenia na prawdziwym robocie: symulator, ograniczona eksploracja.

### 4. Własność Markowa w świecie paczek

Gdy stanem jest samo pole, robot w tym samym polu musi raz jechać po paczkę, a raz dalej, bo paczki już nie ma. Tabela ma jednak dla tego pola jedną wartość każdej akcji, uśrednioną ze wszystkich tych sytuacji. Wartości wychodzą prawie równe (w przebiegu z ziarnem 0 wszystkie akcje w pierwszych polach mają ok. −80), więc zachłanny robot nie ma się czym kierować. W tym przebiegu zatrzymuje się na drugim polu i do końca limitu wybiera `WAIT`. Stan nie zawiera wszystkiego, co ważne dla przyszłości. Gdy stan zawiera też paczki, które jeszcze leżą, każda sytuacja ma osobne wartości i robot uczy się najlepszej kolejności. W prawdziwym magazynie własność Markowa mogłyby łamać np. poziom baterii, ładunek na robocie, inne roboty na trasie albo czas do końca zmiany, jeśli nie ma ich w stanie.

Dobra odpowiedź zawiera:

- wyjaśnienie, że różne sytuacje z różnymi najlepszymi akcjami dzielą ten sam stan;
- przykłady ukrytych zmiennych z prawdziwego magazynu.

### 5. γ = 0,9 a dok odległy o 38 ruchów

Przy γ = 0,9 zwrot dojazdu to −(1 + 0,9 + … + 0,9<sup>37</sup>) = −(1 − 0,9<sup>38</sup>)/0,1 ≈ −9,82, a zwrot jazdy bez końca to −1/(1 − 0,9) = −10. Różnica to tylko 0,18, bo ruchy po kilkudziesięciu krokach prawie się nie liczą. Robot ma więc bardzo słabą zachętę, żeby w ogóle dojechać, a nauka z ε-zachłannym wyborem łatwo się myli. Kałuża za −50 po kilku ruchach ważyłaby za to prawie całą wartość. Przy γ = 1 z limitem kroków zwrot to po prostu minus koszt przejazdu, a każdy ruch mniej się opłaca. γ < 1 ma sens w zadaniach bez końca albo gdy przyszłość naprawdę jest mniej pewna.

Dobra odpowiedź zawiera:

- policzone zwroty (ok. −9,82 i −10) i wniosek, że przy γ = 0,9 dalekie dojazdy prawie się nie liczą;
- uzasadnienie γ = 1 z limitem kroków dla przejazdów, które i tak się kończą.

## Pomiary z notebooka

Wersja wzorcowa, ten sam komputer co przy poprzednich lekcjach.

| Pomiar | Wynik |
|---|---|
| Eksperyment 1, mapa `small` (A*: koszt 6, 10 rozwiniętych węzłów), 400 epizodów, α = 1, ε = 0,1, ziarna 0–2 | zachłanna trasa kosztuje 6 we wszystkich trzech przebiegach; 2876, 2860 i 2903 kroków; pierwszy epizod 44, 30 i 31 kroków |
| Eksperyment 1, mapa `depot` (A*: koszt 38, 124 rozwinięte węzły) | trasa 38 we wszystkich trzech przebiegach; 26 840, 26 904 i 26 815 kroków; pierwszy epizod 251, 686 i 498 kroków |
| Eksperyment 2, poślizg 0,1: robot z A* / Q-learning (2000 epizodów, 3 ziarna) / optimum | 32,06 / 15,32, 15,32, 15,32 / 15,32 |
| Eksperyment 2, poślizg 0,2 | 41,85 / 22,19, 22,48, 23,09 / 22,19 |
| Eksperyment 3, koszt w ostatnich 200 epizodach nauki / koszt polityki zachłannej | ε = 0,05: 17,62 / 15,32; ε = 0,1: 20,27 / 15,32; ε = 0,2: 24,75 / 15,32 |
| Eksperyment 4, `parcels.txt` (optimum 19), 200 epizodów, 5 ziaren | stan pełny: (19, 3) w każdym przebiegu; samo pole: (−200, 0) w każdym przebiegu |
| Eksperyment 4, sześć paczek na `depot` (optimum −9) | 1000 epizodów (401 805 kroków): −490, 1 z 6 paczek, 6181 stanów; 3000 epizodów (648 244 kroki): −9, 6 z 6, 6907 stanów |
| Śliska hala, 20 ziaren (wersja wzorcowa, poza notebookiem): oczekiwany koszt polityki zachłannej, mediana (min–max) | poślizg 0,1, 2000 epizodów: 15,32 (15,32–15,99); 1000 epizodów: 15,32 (15,32–17,05); poślizg 0,2, 2000 epizodów: 22,48 (22,19–26,0) |
| Czas działania notebooka | ok. 16 s na wersję językową |
