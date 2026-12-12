from pathlib import Path

import pytest

from introai.authoring.blocks import BlockError, process_file, render_block


def render(kind, **params):
    return render_block(kind, params)


ESTIMATE_WORKED_PL = """\
Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): 0, 1, 1, 0. \
Stały krok α = 0,5.

Średnia: *Q* ← *Q* + (*r* − *Q*) / *n*. Stały krok: *Q* ← *Q* + α · (*r* − *Q*). \
Oba oszacowania zaczynają od *Q* = 0.

| Przyjazd *n* | Nagroda *r* | Średnia | Stały krok |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 0,5 | 0,5 |
| 3 | 1 | ≈ 0,6667 | 0,75 |
| 4 | 0 | 0,5 | 0,375 |"""

ESTIMATE_WORKED_EN = """\
Outcomes of successive arrivals at one station (1 = free, 0 = occupied): 0, 1, 1, 0. \
Constant step α = 0.5.

Mean: *Q* ← *Q* + (*r* − *Q*) / *n*. Constant step: *Q* ← *Q* + α · (*r* − *Q*). \
Both estimates start from *Q* = 0.

| Arrival *n* | Reward *r* | Mean | Constant step |
|---|---|---|---|
| 1 | 0 | 0 | 0 |
| 2 | 1 | 0.5 | 0.5 |
| 3 | 1 | ≈ 0.6667 | 0.75 |
| 4 | 0 | 0.5 | 0.375 |"""

EPSILON_WORKED_PL = """\
Oszacowania stacji (każda była już odwiedzona), ε = 0,1:

| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Oszacowanie | 0,3 | 0,8 | 0,5 |

Zachłanny wybór to stacja 1. Z prawdopodobieństwem 1 − ε = 0,9 robot jedzie do niej, \
a z prawdopodobieństwem ε = 0,1 losuje jedną z 3 stacji, każdą z szansą ε / 3 ≈ 0,0333, \
także stację 1.

| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo wyboru | ≈ 0,0333 | 0,9 + ε / 3 ≈ 0,9333 | ≈ 0,0333 |"""

EPSILON_EXERCISE_EN = """\
Estimates of the stations (each has been visited), ε = 0.2:

| Station | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Estimate | 0.5 | 0.7 | 0.7 | 0.4 | 0.65 |

Stations 1 and 2 share the highest estimate; the greedy choice is the lower number. \
The greedy choice is station 1. With probability 1 − ε = 0.8 the robot drives there, \
and with probability ε = 0.2 it draws one of the 5 stations, each with chance \
ε / 5 = 0.04, station 1 included.

| Station | 0 | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| Chance of being chosen | 0.04 | 0.8 + ε / 5 = 0.84 | 0.04 | 0.04 | 0.04 |"""

UCB_WORKED_PL = """\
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

Premia to *c* · √(ln *t* / *n*), a UCB1 to *Q* + premia. Przy *c* = √2 robot wybiera \
stację 2, a przy *c* = 0,5 stację 1."""

UCB_EXERCISE_INPUTS_EN = """\
After *t* = 20 charges, ln *t* ≈ 2.9957:

| Station | Arrivals *n* | Estimate *Q* |
|---|---|---|
| 0 | 8 | 0.625 |
| 1 | 6 | 0.5 |
| 2 | 2 | 0.5 |
| 3 | 4 | 0.75 |"""

REGRET_WORKED_PL = """\
| Stacja | 0 | 1 | 2 |
|---|---|---|---|
| Prawdopodobieństwo, że jest wolna | 0,4 | 0,7 | 0,6 |

Kolejne wybory robota: 0, 1, 2, 1, 1.

Najlepsza jest stacja 1 (0,7). Żal jednego ładowania to 0,7 minus prawdopodobieństwo \
wybranej stacji.

| Ładowanie | Stacja | Żal | Łączny żal |
|---|---|---|---|
| 1 | 0 | 0,7 − 0,4 = 0,3 | 0,3 |
| 2 | 1 | 0 | 0,3 |
| 3 | 2 | 0,7 − 0,6 = 0,1 | 0,4 |
| 4 | 1 | 0 | 0,4 |
| 5 | 1 | 0 | 0,4 |

Po 5 ładowaniach łączny żal wynosi 0,4: tyle wolnych przyjazdów robot stracił średnio \
przez to, że nie zawsze wybierał najlepszą stację."""

REGRET_WORKED_EN = """\
| Station | 0 | 1 | 2 |
|---|---|---|---|
| Chance it is free | 0.4 | 0.7 | 0.6 |

The robot's choices, in order: 0, 1, 2, 1, 1.

The best is station 1 (0.7). The regret of one charge is 0.7 minus the chance of the \
station chosen.

| Charge | Station | Regret | Cumulative regret |
|---|---|---|---|
| 1 | 0 | 0.7 − 0.4 = 0.3 | 0.3 |
| 2 | 1 | 0 | 0.3 |
| 3 | 2 | 0.7 − 0.6 = 0.1 | 0.4 |
| 4 | 1 | 0 | 0.4 |
| 5 | 1 | 0 | 0.4 |

After 5 charges the cumulative regret is 0.4: that many free arrivals the robot lost on \
average by not always choosing the best station."""

GREEDY_WORKED_PL = """\
Robot najpierw odwiedza każdą stację raz, a potem zawsze jedzie do stacji o najwyższym \
oszacowaniu, czyli najwyższej średniej nagród (remis: niższy numer). W nawiasach są \
oszacowania stacji 0, 1 i 2; kreska oznacza stację jeszcze nieodwiedzoną.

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

Prawdziwe prawdopodobieństwa, że stacje 0, 1 i 2 są wolne: (0,5; 0,8; 0,55). Najlepsza \
jest stacja 1, ale po jednym pechowym przyjeździe ma oszacowanie 0 i zachłanny robot już \
do niej nie wraca."""

GREEDY_WORKED_EN_END = """\
The true chances that stations 0, 1 and 2 are free: (0.5, 0.8, 0.55). The best is \
station 1, but after one unlucky arrival its estimate is 0, and the greedy robot never \
comes back to it."""

RETURN_WORKED_PL = """\
Nagrody w kolejnych krokach epizodu: −1, −1, −3, −1. Współczynniki dyskontowania: γ = 1 \
i γ = 0,9.

| Krok *t* | Nagroda *r*ₜ | γᵗ, γ = 0,9 | γᵗ · *r*ₜ |
|---|---|---|---|
| 0 | −1 | 1 | −1 |
| 1 | −1 | 0,9 | −0,9 |
| 2 | −3 | 0,81 | −2,43 |
| 3 | −1 | 0,729 | −0,729 |

Zwrot to suma tych składników: przy γ = 1 *G* = −1 − 1 − 3 − 1 = −6, a przy γ = 0,9 \
*G* = −1 − 0,9 − 2,43 − 0,729 = −5,059."""

RETURN_EXERCISE_INPUTS_EN = """\
Rewards in successive steps of an episode: −1, −3, −1, −1, −50. Discount factors: \
γ = 1 and γ = 0.9."""

Q_UPDATE_WORKED_PL = """\
Robot w stanie *s* wybrał akcję N; w tabeli *Q*(*s*, N) = −4. Wartości następnego stanu \
*s*′: N: −3; E: −2,5; S: −5; W: −4. Krok uczenia α = 0,5. Współczynnik dyskontowania \
γ = 1.

Cel to *r* + γ · max *Q*(*s*′, ·), a gdy epizod się kończy, samo *r*. Nowa wartość to \
*Q*(*s*, *a*) + α · (cel − *Q*(*s*, *a*)).

| Przejście | Nagroda *r* | Koniec epizodu? | max *Q*(*s*′, ·) | Cel | Różnica | \
Nowa wartość *Q*(*s*, N) |
|---|---|---|---|---|---|---|
| 1 | −1 | nie | −2,5 | −1 + 1 · (−2,5) = −3,5 | −3,5 − (−4) = 0,5 | \
−4 + 0,5 · 0,5 = −3,75 |
| 2 | −50 | tak | nie liczy się | −50 | −50 − (−4) = −46 | −4 + 0,5 · (−46) = −27 |"""

Q_UPDATE_EXERCISE_INPUTS_EN = """\
The robot in state *s* chose action E; the table has *Q*(*s*, E) = −6. The values of the \
next state *s*′: N: −4.5, E: −5, S: −7, W: −6.5. Learning rate α = 0.5. Discount factor \
γ = 1.

| Transition | Reward *r* | Episode over? |
|---|---|---|
| 1 | −1 | no |
| 2 | −50 | yes |"""

POLICY_WORKED_PL = """\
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
```"""

POLICY_EXERCISE_INPUTS_EN = """\
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
#####
#R..#
#.WD#
#####
```

*Q*-values after learning:

| Cell | N | E | S | W |
|---|---|---|---|---|
| (1, 1) | −4 | −3.1 | −3.1 | −4.2 |
| (1, 2) | −3.1 | −2 | −27.5 | −4.1 |
| (1, 3) | −2.9 | −2 | −1 | −3 |
| (2, 1) | −4 | −26 | −5.1 | −5 |"""


@pytest.mark.parametrize(
    ("kind", "example", "lang", "expected"),
    [
        ("estimate-trace", "estimate_worked", "pl", ESTIMATE_WORKED_PL),
        ("estimate-trace", "estimate_worked", "en", ESTIMATE_WORKED_EN),
        ("epsilon-table", "epsilon_worked", "pl", EPSILON_WORKED_PL),
        ("epsilon-table", "epsilon_exercise", "en", EPSILON_EXERCISE_EN),
        ("ucb-table", "ucb_worked", "pl", UCB_WORKED_PL),
        ("regret-table", "regret_worked", "pl", REGRET_WORKED_PL),
        ("regret-table", "regret_worked", "en", REGRET_WORKED_EN),
        ("bandit-trace", "greedy_worked", "pl", GREEDY_WORKED_PL),
        ("return-table", "return_worked", "pl", RETURN_WORKED_PL),
        ("q-update", "q_update_worked", "pl", Q_UPDATE_WORKED_PL),
        ("policy-grid", "policy_worked", "pl", POLICY_WORKED_PL),
    ],
)
def test_worked_blocks(kind, example, lang, expected):
    assert render(kind, example=example, lang=lang) == expected


def test_bandit_trace_in_english():
    text = render("bandit-trace", example="greedy_worked", lang="en")
    assert text.endswith(GREEDY_WORKED_EN_END)
    assert "| 4 | (1, 0, 1) | 0 | highest estimate, tie → lower number | 0 | 0.5 |" in text


@pytest.mark.parametrize(
    ("kind", "example", "expected"),
    [
        ("ucb-table", "ucb_exercise", UCB_EXERCISE_INPUTS_EN),
        ("return-table", "return_exercise", RETURN_EXERCISE_INPUTS_EN),
        ("q-update", "q_update_exercise", Q_UPDATE_EXERCISE_INPUTS_EN),
        ("policy-grid", "policy_exercise", POLICY_EXERCISE_INPUTS_EN),
    ],
)
def test_exercise_inputs(kind, example, expected):
    assert render(kind, example=example, lang="en", show="inputs") == expected


def test_inputs_of_the_other_exercises():
    text = render("estimate-trace", example="estimate_exercise", lang="pl", show="inputs")
    assert text == (
        "Wyniki kolejnych przyjazdów do jednej stacji (1 = wolna, 0 = zajęta): 1, 0, 0, 1, 1. "
        "Stały krok α = 0,5."
    )
    text = render("epsilon-table", example="epsilon_exercise", lang="pl", show="inputs")
    assert text.endswith("| Oszacowanie | 0,5 | 0,7 | 0,7 | 0,4 | 0,65 |")
    assert "0,84" not in text
    text = render("regret-table", example="regret_exercise", lang="pl", show="inputs")
    assert text.endswith("Kolejne wybory robota: 0, 1, 2, 2, 1, 2, 2, 2.")
    assert "żal" not in text


def test_exercise_answers_in_full_blocks():
    full = render("ucb-table", example="ucb_exercise", lang="pl")
    assert "≈ 2,2308" in full
    assert "Przy *c* = √2 robot wybiera stację 2, a przy *c* = 0,5 stację 3." in full
    assert "= −38,044" in render("return-table", example="return_exercise", lang="pl")
    full = render("q-update", example="q_update_exercise", lang="pl")
    assert "−5,75" in full and "−28" in full
    assert "#→→↓#" in render("policy-grid", example="policy_exercise", lang="en")


@pytest.mark.parametrize(
    ("line", "refused"),
    [
        ("estimate-trace example=estimate_exercise lang=pl", True),
        ("estimate-trace example=estimate_exercise lang=pl show=inputs", False),
        ("estimate-trace example=estimate_worked lang=pl", False),
        ("epsilon-table example=epsilon_exercise lang=en", True),
        ("ucb-table example=ucb_exercise lang=pl", True),
        ("ucb-table example=ucb_exercise lang=pl show=inputs", False),
        ("regret-table example=regret_exercise lang=en", True),
        ("return-table example=return_exercise lang=pl", True),
        ("q-update example=q_update_exercise lang=en", True),
        ("policy-grid example=policy_exercise lang=pl", True),
        ("policy-grid example=policy_exercise lang=pl show=inputs", False),
        ("bandit-trace example=greedy_worked lang=pl", False),
    ],
)
def test_exercise_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "08_x" / "01_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    ("kind", "params"),
    [
        ("estimate-trace", {"example": "nope", "lang": "pl"}),
        ("estimate-trace", {"example": "ucb_worked", "lang": "pl"}),
        ("ucb-table", {"example": "ucb_worked", "lang": "de"}),
        ("policy-grid", {"example": "policy_worked", "lang": "pl", "show": "some"}),
        ("bandit-trace", {"example": "greedy_worked", "lang": "pl", "show": "inputs"}),
    ],
)
def test_bad_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)


# --- lessons 8.3 and 8.4 ------------------------------------------------------------------

BELLMAN_WORKED_PL = """\
Pole (2, 2) w hali z poślizgiem *p* = 0,1: robot jedzie w wybranym kierunku \
z prawdopodobieństwem 0,8, a z prawdopodobieństwem 0,1 zsuwa się w każdą z dwóch stron. \
Każdy ruch, także odbicie od ściany, to nagroda −1. Wjazd w kałużę to nagroda −50 i koniec \
epizodu. γ = 1.

Obecne wartości: N: −5, E: −3, S: ściana (robot zostaje w polu, którego obecna wartość to \
−6), W: −7.

*Q*(*s*, *a*) to suma po wynikach akcji: prawdopodobieństwo · (nagroda + γ · wartość \
następnego pola). Gdy wynik kończy epizod, zostaje samo prawdopodobieństwo · nagroda.

| Akcja | Wyniki: kierunek, prawdopodobieństwo · (nagroda + γ · wartość) | *Q*(*s*, *a*) |
|---|---|---|
| N | N: 0,8 · (−1 + (−5)); W: 0,1 · (−1 + (−7)); E: 0,1 · (−1 + (−3)) | \
−4,8 − 0,8 − 0,4 = −6 |
| E | E: 0,8 · (−1 + (−3)); N: 0,1 · (−1 + (−5)); S: 0,1 · (−1 + (−6)) | \
−3,2 − 0,6 − 0,7 = −4,5 |
| S | S: 0,8 · (−1 + (−6)); E: 0,1 · (−1 + (−3)); W: 0,1 · (−1 + (−7)) | \
−5,6 − 0,4 − 0,8 = −6,8 |
| W | W: 0,8 · (−1 + (−7)); S: 0,1 · (−1 + (−6)); N: 0,1 · (−1 + (−5)) | \
−6,4 − 0,7 − 0,6 = −7,7 |

Największe *Q* ma akcja E, więc nowa wartość pola to *V*(*s*) = max *Q*(*s*, ·) = −4,5."""

BELLMAN_EXERCISE_INPUTS_EN = """\
Cell (2, 2) in a hall with slip *p* = 0.1: the robot moves in the chosen direction with \
probability 0.8 and slides to each of the two sides with probability 0.1. Every move, a \
bump into a wall too, earns −1. Driving into a puddle earns −50 and ends the episode. γ = 1.

Current values: N: −4, E: −2, S: a puddle, W: −6."""

SWEEPS_WORKED_PL = """\
Mapa (`R` to start, `D` dok, `~` strefa wolnej jazdy):

```text
######
#R.~D#
######
```

Bez poślizgu, γ = 1. Nagroda za ruch to minus jego koszt: wjazd w strefę wolnej jazdy \
kosztuje 3, każdy inny ruch i odbicie od ściany 1. Wszystkie wartości zaczynają od 0, a dok \
zawsze ma wartość 0. Jeden przebieg liczy nową wartość każdego pola z wartości \
z poprzedniego przebiegu.

| Przebieg | (1, 1) | (1, 2) | (1, 3) | Największa zmiana |
|---|---|---|---|---|
| 1 | −1 | −1 | −1 | 1 |
| 2 | −2 | −2 | −1 | 1 |
| 3 | −3 | −3 | −1 | 1 |
| 4 | −4 | −4 | −1 | 1 |
| 5 | −5 | −4 | −1 | 1 |
| 6 | −5 | −4 | −1 | 0 |

Przebieg 6 nie zmienia już żadnej wartości, więc iteracja kończy się po 6 przebiegach."""

SWEEPS_EXERCISE_INPUTS_EN = """\
Map (`R` is the start, `D` the dock, `~` a slow zone):

```text
#######
#R..~D#
#######
```

No slip, γ = 1. The reward of a move is minus its cost: entering the slow zone costs 3, \
any other move or a bump into a wall 1. All values start at 0, and the dock always has the \
value 0. One sweep computes every cell's new value from the values of the previous sweep."""

LOOP_WORKED_EN = """\
The robot is 6 moves from the dock (in Manhattan distance). Every move earns −1. The naive \
bonus adds +2 for a move that brings the robot closer to the dock. The potential is \
Φ(*s*) = −(the distance from *s* to the dock), and shaping adds \
*F* = γ · Φ(*s*′) − Φ(*s*), γ = 1. The robot takes a step towards the dock, then a step \
back.

| Move | Reward | Naive bonus | *F* with the potential |
|---|---|---|---|
| a step closer, distance 6 → 5 | −1 | +2 | 1 · (−5) − (−6) = 1 |
| a step back, distance 5 → 6 | −1 | 0 | 1 · (−6) − (−5) = −1 |

The return of the loop is the reward of the first step plus γ times the reward of the \
second. With the naive bonus: (−1 + 2) + (−1 + 0) = 0. With potential shaping: \
(−1 + 1) + (−1 + (−1)) = −2."""

LOOP_EXERCISE_INPUTS_PL = """\
Robot stoi 9 ruchów od doku (w odległości Manhattan). Każdy ruch to nagroda −1. Naiwna \
premia dodaje +3 za ruch, który zbliża robota do doku. Potencjał to \
Φ(*s*) = −(odległość *s* od doku), a kształtowanie dodaje \
*F* = γ · Φ(*s*′) − Φ(*s*), γ = 0,9. Robot robi krok w stronę doku, a potem krok z powrotem."""

DESIGNS_WORKED_EN = """\
Map (`R` is the start, `D` the dock, `W` a puddle):

```text
############
#W..R.....D#
############
```

The puddle is 3 moves from `R`, and the dock 6. No slip, γ = 1. Each design gives a \
reward for every move (a bump into a wall too) and adds a penalty for driving into a \
puddle and a bonus for reaching the dock. The robot follows the best policy from value \
iteration, and a tie is decided by the order N, E, S, W.

| Design | Move | Puddle | Dock |
|---|---|---|---|
| X | −1 | −2 | 0 |
| Y | +1 | −10 | +10 |
| Z | −1 | −20 | 0 |

Returns from `R`:

| Design | Driving to the puddle | Driving to the dock | Bumping into a wall forever | \
What the robot does |
|---|---|---|---|---|
| X | 3 · (−1) + (−2) = −5 | 6 · (−1) + 0 = −6 | −∞ | drives into the puddle |
| Y | 3 · 1 + (−10) = −7 | 6 · 1 + 10 = 16 | +∞ | never arrives: driving in circles \
earns a reward without end, so the values grow without limit |
| Z | 3 · (−1) + (−20) = −23 | 6 · (−1) + 0 = −6 | −∞ | reaches the dock |"""

DESIGNS_EXERCISE_INPUTS_PL = """\
Mapa (`R` to start, `D` dok, `W` kałuża):

```text
####################
#W.R..............D#
####################
```

Kałuża jest 2 ruchy od `R`, a dok 15. Bez poślizgu, γ = 1. Każdy projekt daje nagrodę za \
każdy ruch (także odbicie od ściany), a do niej dodaje karę za wjazd w kałużę i premię za \
dojazd do doku. Robot jedzie według najlepszej polityki z iteracji wartości, a remis \
rozstrzyga kolejność N, E, S, W.

| Projekt | Ruch | Kałuża | Dok |
|---|---|---|---|
| A | −1 | −10 | 0 |
| B | +1 | −100 | +50 |
| C | 0 | −100 | +100 |
| D | −1 | −100 | 0 |"""


def test_bellman_update_worked():
    assert render("bellman-update", example="bellman_worked", lang="pl") == BELLMAN_WORKED_PL
    en = render("bellman-update", example="bellman_worked", lang="en")
    assert en.endswith(
        "Action E has the largest *Q*, so the cell's new value is "
        "*V*(*s*) = max *Q*(*s*, ·) = −4.5."
    )
    assert "| E | E: 0.8 · (−1 + (−3)); N: 0.1 · (−1 + (−5)); S: 0.1 · (−1 + (−6)) |" in en


def test_sweep_table_worked():
    assert render("sweep-table", example="sweeps_worked", lang="pl") == SWEEPS_WORKED_PL
    en = render("sweep-table", example="sweeps_worked", lang="en")
    assert en.endswith("Sweep 6 changes no value any more, so the iteration stops after 6 sweeps.")
    assert "| Sweep | (1, 1) | (1, 2) | (1, 3) | Largest change |" in en


def test_loop_return_worked():
    assert render("loop-return", example="loop_worked", lang="en") == LOOP_WORKED_EN
    pl = render("loop-return", example="loop_worked", lang="pl")
    assert "| krok bliżej, odległość 6 → 5 | −1 | +2 | 1 · (−5) − (−6) = 1 |" in pl
    assert pl.endswith(
        "Zwrot pętli to nagroda za pierwszy krok plus γ razy nagroda za drugi. Z naiwną "
        "premią: (−1 + 2) + (−1 + 0) = 0. Z kształtowaniem przez potencjał: "
        "(−1 + 1) + (−1 + (−1)) = −2."
    )
    assert "| razem |" not in pl


def test_reward_designs_worked():
    assert render("reward-designs", example="designs_worked", lang="en") == DESIGNS_WORKED_EN
    pl = render("reward-designs", example="designs_worked", lang="pl")
    assert "| X | 3 · (−1) + (−2) = −5 | 6 · (−1) + 0 = −6 | −∞ | wjeżdża w kałużę |" in pl
    assert pl.endswith("| Z | 3 · (−1) + (−20) = −23 | 6 · (−1) + 0 = −6 | −∞ | dojeżdża do doku |")


@pytest.mark.parametrize(
    ("kind", "example", "lang", "expected"),
    [
        ("bellman-update", "bellman_exercise", "en", BELLMAN_EXERCISE_INPUTS_EN),
        ("sweep-table", "sweeps_exercise", "en", SWEEPS_EXERCISE_INPUTS_EN),
        ("loop-return", "loop_exercise", "pl", LOOP_EXERCISE_INPUTS_PL),
        ("reward-designs", "designs_exercise", "pl", DESIGNS_EXERCISE_INPUTS_PL),
    ],
)
def test_inputs_of_the_lesson_8_3_and_8_4_exercises(kind, example, lang, expected):
    assert render(kind, example=example, lang=lang, show="inputs") == expected


def test_answers_of_the_lesson_8_3_and_8_4_exercises_in_full_blocks():
    full = render("bellman-update", example="bellman_exercise", lang="pl")
    assert "= −5 |" in full and "= −7,9 |" in full
    assert full.endswith("Największe *Q* ma akcja N, więc nowa wartość pola to "
                         "*V*(*s*) = max *Q*(*s*, ·) = −5.")  # fmt: skip
    full = render("sweep-table", example="sweeps_exercise", lang="pl")
    assert "| 5 | −5 | −5 | −4 | −1 | 1 |" in full
    assert full.endswith("po 7 przebiegach.")
    full = render("loop-return", example="loop_exercise", lang="en")
    assert "| a step closer, distance 9 → 8 | −1 | +3 | 0.9 · (−8) − (−9) = 1.8 |" in full
    assert full.endswith(
        "With the naive bonus: (−1 + 3) + 0.9 · (−1 + 0) = 1.1. With potential shaping: "
        "(−1 + 1.8) + 0.9 · (−1 + (−0.1)) = −0.19."
    )
    full = render("reward-designs", example="designs_exercise", lang="en")
    assert (
        "| C | 2 · 0 + (−100) = −100 | 15 · 0 + 100 = 100 | 0 | never arrives: a bump into the "
        "wall is worth as much as a move towards the dock, because the dock can always be "
        "reached later, so the robot puts off arriving forever |"
    ) in full
    assert "| A | 2 · (−1) + (−10) = −12 |" in full


@pytest.mark.parametrize(
    ("line", "refused"),
    [
        ("bellman-update example=bellman_exercise lang=pl", True),
        ("bellman-update example=bellman_exercise lang=pl show=inputs", False),
        ("bellman-update example=bellman_worked lang=en", False),
        ("sweep-table example=sweeps_exercise lang=en", True),
        ("sweep-table example=sweeps_exercise lang=en show=inputs", False),
        ("loop-return example=loop_exercise lang=pl", True),
        ("reward-designs example=designs_exercise lang=en", True),
        ("reward-designs example=designs_exercise lang=en show=inputs", False),
        ("reward-designs example=designs_worked lang=pl", False),
    ],
)
def test_lesson_8_3_and_8_4_answers_are_refused_in_lessons(tmp_path: Path, line, refused):
    lesson = tmp_path / "modules" / "08_x" / "03_y"
    lesson.mkdir(parents=True)
    page = lesson / "README.md"
    page.write_text(f"<!-- generated:{line} -->\n<!-- /generated -->\n")
    assert bool(process_file(page, check=False, repo_root=tmp_path)) == refused


@pytest.mark.parametrize(
    ("kind", "params"),
    [
        ("bellman-update", {"example": "sweeps_worked", "lang": "pl"}),
        ("sweep-table", {"example": "nope", "lang": "en"}),
        ("loop-return", {"example": "loop_worked", "lang": "de"}),
        ("reward-designs", {"example": "designs_worked", "lang": "pl", "show": "answers"}),
    ],
)
def test_bad_lesson_8_3_and_8_4_blocks_are_refused(kind, params):
    with pytest.raises(BlockError):
        render_block(kind, params)
