"""Small examples of module 8: worked examples and Part A exercises.

The generated blocks (``introai.authoring.reinforcement_blocks``) and the lesson tests
read them from here, so the numbers in the READMEs, the answers and the tests stay the
same.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass

from introai.reinforcement.hall import _MOVES, _SIDES, ACTIONS, Hall, HallMap
from introai.world.warehouse import Cell

# --- lesson 8.1 -------------------------------------------------------------------------


@dataclass(frozen=True)
class EstimateExample:
    """The rewards of one station in the order they came, and a constant step α."""

    rewards: tuple[int, ...]
    alpha: float

    def means(self) -> list[float]:
        """The mean after each reward."""
        total, out = 0.0, []
        for n, reward in enumerate(self.rewards, 1):
            total += reward
            out.append(total / n)
        return out

    def constant_step(self) -> list[float]:
        """The estimate with the constant step α after each reward, starting from 0."""
        estimate, out = 0.0, []
        for reward in self.rewards:
            estimate += self.alpha * (reward - estimate)
            out.append(estimate)
        return out


@dataclass(frozen=True)
class EpsilonExample:
    """Estimates of stations that have all been visited, and ε."""

    estimates: tuple[float, ...]
    epsilon: float

    def greedy(self) -> int:
        """The station with the highest estimate; ties go to the lowest number."""
        return self.estimates.index(max(self.estimates))

    def probabilities(self) -> list[float]:
        """The chance that ε-greedy chooses each station."""
        k = len(self.estimates)
        return [
            (1 - self.epsilon if i == self.greedy() else 0.0) + self.epsilon / k for i in range(k)
        ]


@dataclass(frozen=True)
class UcbExample:
    """Estimates and counts after some charges, and the constants *c* to compare."""

    estimates: tuple[float, ...]
    counts: tuple[int, ...]
    cs: tuple[float, ...] = (math.sqrt(2), 0.5)

    @property
    def t(self) -> int:
        return sum(self.counts)

    @property
    def log_t(self) -> float:
        return math.log(self.t)

    def bonuses(self, c: float) -> list[float]:
        return [c * math.sqrt(self.log_t / n) for n in self.counts]

    def scores(self, c: float) -> list[float]:
        return [e + b for e, b in zip(self.estimates, self.bonuses(c), strict=True)]

    def choice(self, c: float) -> int:
        scores = self.scores(c)
        return scores.index(max(scores))


@dataclass(frozen=True)
class RegretExample:
    """The true probabilities and the stations a robot chose, in order."""

    probabilities: tuple[float, ...]
    choices: tuple[int, ...]

    def regrets(self) -> list[float]:
        best = max(self.probabilities)
        return [best - self.probabilities[c] for c in self.choices]

    def cumulative(self) -> list[float]:
        total, out = 0.0, []
        for r in self.regrets():
            total += r
            out.append(total)
        return out


@dataclass(frozen=True)
class GreedyRow:
    """One charge of a greedy robot (``charge`` counts from 1)."""

    charge: int
    estimates_before: tuple[float, ...]
    counts_before: tuple[int, ...]
    choice: int
    unvisited: bool
    reward: int
    estimates_after: tuple[float, ...]


@dataclass(frozen=True)
class GreedyTraceExample:
    """Scripted outcomes of successive arrivals at each station, and the true probabilities."""

    outcomes: tuple[tuple[int, ...], ...]
    probabilities: tuple[float, ...]

    def rows(self) -> list[GreedyRow]:
        """Greedy with unvisited stations first, until every scripted outcome is used."""
        k = len(self.outcomes)
        estimates, counts = [0.0] * k, [0] * k
        rows = []
        for charge in range(1, sum(len(o) for o in self.outcomes) + 1):
            unvisited = 0 in counts
            choice = counts.index(0) if unvisited else estimates.index(max(estimates))
            reward = self.outcomes[choice][counts[choice]]
            before = (tuple(estimates), tuple(counts))
            counts[choice] += 1
            estimates[choice] += (reward - estimates[choice]) / counts[choice]
            rows.append(GreedyRow(charge, *before, choice, unvisited, reward, tuple(estimates)))
        return rows


def estimate_worked() -> EstimateExample:
    return EstimateExample((0, 1, 1, 0), 0.5)


def estimate_exercise() -> EstimateExample:
    return EstimateExample((1, 0, 0, 1, 1), 0.5)


def epsilon_worked() -> EpsilonExample:
    return EpsilonExample((0.3, 0.8, 0.5), 0.1)


def epsilon_exercise() -> EpsilonExample:
    return EpsilonExample((0.50, 0.70, 0.70, 0.40, 0.65), 0.2)


def ucb_worked() -> UcbExample:
    return UcbExample((0.6, 2 / 3, 0.5), (5, 3, 2))


def ucb_exercise() -> UcbExample:
    return UcbExample((0.625, 0.5, 0.5, 0.75), (8, 6, 2, 4))


def regret_worked() -> RegretExample:
    return RegretExample((0.4, 0.7, 0.6), (0, 1, 2, 1, 1))


def regret_exercise() -> RegretExample:
    return RegretExample((0.5, 0.8, 0.6), (0, 1, 2, 2, 1, 2, 2, 2))


def greedy_worked() -> GreedyTraceExample:
    return GreedyTraceExample(((1, 0, 1), (0,), (1, 1, 0, 0)), (0.5, 0.8, 0.55))


# --- lesson 8.2 -------------------------------------------------------------------------


@dataclass(frozen=True)
class ReturnExample:
    """The rewards of one episode, in order, and the discount factors to compare."""

    rewards: tuple[float, ...]
    gammas: tuple[float, ...] = (1.0, 0.9)

    def discounted(self, gamma: float) -> list[float]:
        return [gamma**t * r for t, r in enumerate(self.rewards)]

    def total(self, gamma: float) -> float:
        return sum(self.discounted(gamma))


@dataclass(frozen=True)
class QUpdateExample:
    """Q(s, a), the values of the next state (N, E, S, W), and transitions (reward, done)."""

    value: float
    action: str
    next_values: tuple[float, float, float, float]
    transitions: tuple[tuple[float, bool], ...]
    alpha: float = 0.5
    gamma: float = 1.0

    def target(self, i: int) -> float:
        reward, done = self.transitions[i]
        return reward if done else reward + self.gamma * max(self.next_values)

    def new_value(self, i: int) -> float:
        return self.value + self.alpha * (self.target(i) - self.value)


@dataclass(frozen=True)
class PolicyExample:
    """A small hall and a learned Q-table: for each cell, Q of N, E, S and W."""

    map_text: str
    q: tuple[tuple[Cell, tuple[float, float, float, float]], ...]

    def hall_map(self) -> HallMap:
        return HallMap.from_text(self.map_text)

    def greedy(self) -> dict[Cell, str]:
        """The action with the highest Q in each cell; ties go to the first in N, E, S, W."""
        return {cell: ACTIONS[values.index(max(values))] for cell, values in self.q}


def return_worked() -> ReturnExample:
    return ReturnExample((-1, -1, -3, -1))


def return_exercise() -> ReturnExample:
    return ReturnExample((-1, -3, -1, -1, -50))


def q_update_worked() -> QUpdateExample:
    return QUpdateExample(-4.0, "N", (-3.0, -2.5, -5.0, -4.0), ((-1, False), (-50, True)))


def q_update_exercise() -> QUpdateExample:
    return QUpdateExample(-6.0, "E", (-4.5, -5.0, -7.0, -6.5), ((-1, False), (-50, True)))


def policy_worked() -> PolicyExample:
    return PolicyExample(
        "####\n#R.#\n#.D#\n####\n",
        (
            ((1, 1), (-2.2, -2.0, -2.0, -2.3)),
            ((1, 2), (-2.1, -2.0, -1.0, -2.2)),
            ((2, 1), (-2.0, -1.0, -2.1, -2.1)),
        ),
    )


def policy_exercise() -> PolicyExample:
    return PolicyExample(
        "#####\n#R..#\n#.WD#\n#####\n",
        (
            ((1, 1), (-4.0, -3.1, -3.1, -4.2)),
            ((1, 2), (-3.1, -2.0, -27.5, -4.1)),
            ((1, 3), (-2.9, -2.0, -1.0, -3.0)),
            ((2, 1), (-4.0, -26.0, -5.1, -5.0)),
        ),
    )


# --- lesson 8.3 -------------------------------------------------------------------------


@dataclass(frozen=True)
class BellmanTerm:
    """One outcome of an action: where the robot goes, how likely, and its share of Q."""

    direction: str
    probability: float
    kind: str  # "cell", "wall" or "puddle"
    reward: float
    next_value: float | None  # None when the episode ends
    term: float


@dataclass(frozen=True)
class BellmanExample:
    """One cell of a small hall: its neighbours' current values, the slip and γ.

    ``neighbours`` gives, in the order N, E, S, W, ``("cell", value)``, ``("wall", None)``
    or ``("puddle", None)``. A bump into a wall keeps the cell's own value ``own_value``.
    """

    map_text: str
    cell: Cell
    neighbours: tuple[tuple[str, float | None], ...]
    own_value: float
    slip: float
    move: float = -1.0
    splash: float = 50.0
    gamma: float = 1.0

    def neighbour_values(self) -> list[float]:
        """The value behind each direction (a wall: the own value, a puddle: −∞)."""
        return [
            self.own_value if kind == "wall" else -math.inf if kind == "puddle" else value
            for kind, value in self.neighbours
        ]  # type: ignore[misc]

    def _term(self, direction: str, probability: float) -> BellmanTerm:
        kind, value = self.neighbours[ACTIONS.index(direction)]
        if kind == "puddle":
            reward, next_value = -self.splash, None
            term = probability * reward
        else:
            reward = self.move
            next_value = self.own_value if kind == "wall" else value
            term = probability * (reward + self.gamma * next_value)  # type: ignore[operator]
        return BellmanTerm(direction, probability, kind, reward, next_value, term)

    def outcomes(self, action: str) -> list[BellmanTerm]:
        """The intended move first, then the slips to the left and to the right."""
        left, right = _SIDES[action]
        return [
            self._term(action, 1 - 2 * self.slip),
            self._term(left, self.slip),
            self._term(right, self.slip),
        ]

    def q(self, action: str) -> float:
        return sum(row.term for row in self.outcomes(action))

    def best(self) -> str:
        """The action with the largest Q; ties go to the first in N, E, S, W."""
        qs = [self.q(a) for a in ACTIONS]
        return ACTIONS[qs.index(max(qs))]

    def hall_values(self) -> dict[Cell, float]:
        """The values of the cell and of its free neighbours, as cells of ``map_text``."""
        values = {self.cell: self.own_value}
        for direction, (kind, value) in zip(ACTIONS, self.neighbours, strict=True):
            if kind == "cell":
                d_row, d_col = _MOVES[direction]
                values[(self.cell[0] + d_row, self.cell[1] + d_col)] = value  # type: ignore[assignment]
        return values


@dataclass(frozen=True)
class SweepRow:
    sweep: int
    values: tuple[float, ...]
    change: float


@dataclass(frozen=True)
class SweepsExample:
    """A small hall without slip; value iteration with synchronous sweeps from 0."""

    map_text: str
    gamma: float = 1.0

    def hall(self) -> Hall:
        return Hall(HallMap.from_text(self.map_text))

    def cells(self) -> list[Cell]:
        """The non-terminal cells, in the order of the hall's states."""
        hall = self.hall()
        return [s for s in hall.states if not hall.is_terminal(s)]

    def rows(self, tol: float = 1e-9) -> list[SweepRow]:
        """One row per sweep, up to the first sweep that changes no value by ``tol``."""
        hall = self.hall()
        values = dict.fromkeys(hall.states, 0.0)
        rows: list[SweepRow] = []
        while True:
            new = dict(values)
            for s in self.cells():
                new[s] = max(
                    sum(o.probability * (o.reward + (0.0 if o.done else
                                                     self.gamma * values[o.next_state]))
                        for o in hall.outcomes(s, a))
                    for a in ACTIONS
                )  # fmt: skip
            change = max(abs(new[s] - values[s]) for s in self.cells())
            values = new
            rows.append(SweepRow(len(rows) + 1, tuple(values[s] for s in self.cells()), change))
            if change < tol:
                return rows


def bellman_worked() -> BellmanExample:
    return BellmanExample(
        "######\n#...D#\n#.R..#\n######\n",
        (2, 2),
        (("cell", -5.0), ("cell", -3.0), ("wall", None), ("cell", -7.0)),
        own_value=-6.0,
        slip=0.1,
    )


def bellman_exercise() -> BellmanExample:
    return BellmanExample(
        "######\n#....#\n#.R..#\n#.W.D#\n######\n",
        (2, 2),
        (("cell", -4.0), ("cell", -2.0), ("puddle", None), ("cell", -6.0)),
        own_value=-5.0,
        slip=0.1,
    )


def sweeps_worked() -> SweepsExample:
    return SweepsExample("######\n#R.~D#\n######\n")


def sweeps_exercise() -> SweepsExample:
    return SweepsExample("#######\n#R..~D#\n#######\n")


# --- lesson 8.4 -------------------------------------------------------------------------


@dataclass(frozen=True)
class LoopRow:
    what: str  # "closer" or "back"
    reward: float
    bonus: float
    shaping: float


@dataclass(frozen=True)
class LoopExample:
    """A step closer to the dock and a step back, from ``distance`` moves away.

    The naive bonus pays ``bonus`` for a move closer; the potential is
    Φ = −(the Manhattan distance to the dock).
    """

    bonus: float
    distance: int
    move: float = -1.0
    gamma: float = 1.0

    def rows(self) -> list[LoopRow]:
        near, far = -(self.distance - 1), -self.distance
        return [
            LoopRow("closer", self.move, self.bonus, self.gamma * near - far),
            LoopRow("back", self.move, 0.0, self.gamma * far - near),
        ]

    def naive_total(self) -> float:
        """The return of the loop with the naive bonus: the second step discounted by γ."""
        closer, back = self.rows()
        return closer.reward + closer.bonus + self.gamma * (back.reward + back.bonus)

    def potential_total(self) -> float:
        """The return of the loop with potential shaping: the second step discounted by γ."""
        closer, back = self.rows()
        return closer.reward + closer.shaping + self.gamma * (back.reward + back.shaping)


@dataclass(frozen=True)
class Design:
    """A reward design: ``move`` for every move (a bump too), plus ``puddle`` for driving
    into a puddle and ``dock`` for reaching the dock."""

    name: str
    move: float
    puddle: float
    dock: float


@dataclass(frozen=True)
class DesignsExample:
    """A corridor with a puddle on one side of ``R`` and the dock on the other."""

    map_text: str
    designs: tuple[Design, ...]

    def hall(self) -> Hall:
        return Hall(HallMap.from_text(self.map_text))

    def design(self, name: str) -> Design:
        return next(d for d in self.designs if d.name == name)

    def dock_moves(self) -> int:
        hall = self.hall()
        return abs(hall.dock[1] - hall.start[1]) + abs(hall.dock[0] - hall.start[0])

    def puddle_moves(self) -> int:
        hall = self.hall()
        return min(abs(p[1] - hall.start[1]) + abs(p[0] - hall.start[0])
                   for p in hall.map.puddles)  # fmt: skip

    def puddle_return(self, name: str) -> float:
        d = self.design(name)
        return self.puddle_moves() * d.move + d.puddle

    def dock_return(self, name: str) -> float:
        d = self.design(name)
        return self.dock_moves() * d.move + d.dock

    def stay_return(self, name: str) -> float:
        """Bumping into a wall forever: the move reward summed without end."""
        move = self.design(name).move
        return 0.0 if move == 0 else math.copysign(math.inf, move)

    def reward_fn(self, name: str) -> Callable[[Cell, Cell], float]:
        d, hall = self.design(name), self.hall()

        def reward(state: Cell, next_state: Cell) -> float:
            if next_state in hall.map.puddles:
                return d.move + d.puddle
            if next_state == hall.dock:
                return d.move + d.dock
            return d.move

        return reward

    def outcome(self, name: str) -> str:
        """What the best policy does from ``R``: ``"puddle"``, ``"dock"`` or ``"never"``.

        Values that do not settle (a loop pays) count as ``"never"``.
        """
        from introai.reinforcement.rewards import RewardedHall, best_policy, ending, follow

        hall = self.hall()
        model = RewardedHall(hall, self.reward_fn(name))
        try:
            policy = best_policy(model, max_iterations=2000)
        except RuntimeError:
            return "never"
        return ending(hall, follow(model, policy, hall.start, max_steps=4 * len(hall.states)))


def loop_worked() -> LoopExample:
    return LoopExample(bonus=2.0, distance=6)


def loop_exercise() -> LoopExample:
    return LoopExample(bonus=3.0, distance=9, gamma=0.9)


def designs_worked() -> DesignsExample:
    return DesignsExample(
        "#" * 12 + "\n#W..R.....D#\n" + "#" * 12 + "\n",
        (Design("X", -1, -2, 0), Design("Y", 1, -10, 10), Design("Z", -1, -20, 0)),
    )


def designs_exercise() -> DesignsExample:
    return DesignsExample(
        "#" * 20 + "\n#W.R" + "." * 14 + "D#\n" + "#" * 20 + "\n",
        (
            Design("A", -1, -10, 0),
            Design("B", 1, -100, 50),
            Design("C", 0, -100, 100),
            Design("D", -1, -100, 0),
        ),
    )


REINFORCEMENT_EXAMPLES: dict[str, Callable[[], object]] = {
    "estimate_worked": estimate_worked,
    "estimate_exercise": estimate_exercise,
    "epsilon_worked": epsilon_worked,
    "epsilon_exercise": epsilon_exercise,
    "ucb_worked": ucb_worked,
    "ucb_exercise": ucb_exercise,
    "regret_worked": regret_worked,
    "regret_exercise": regret_exercise,
    "greedy_worked": greedy_worked,
    "return_worked": return_worked,
    "return_exercise": return_exercise,
    "q_update_worked": q_update_worked,
    "q_update_exercise": q_update_exercise,
    "policy_worked": policy_worked,
    "policy_exercise": policy_exercise,
    "bellman_worked": bellman_worked,
    "bellman_exercise": bellman_exercise,
    "sweeps_worked": sweeps_worked,
    "sweeps_exercise": sweeps_exercise,
    "loop_worked": loop_worked,
    "loop_exercise": loop_exercise,
    "designs_worked": designs_worked,
    "designs_exercise": designs_exercise,
}

REINFORCEMENT_EXERCISES = {
    "estimate_exercise",
    "epsilon_exercise",
    "ucb_exercise",
    "regret_exercise",
    "return_exercise",
    "q_update_exercise",
    "policy_exercise",
    "bellman_exercise",
    "sweeps_exercise",
    "loop_exercise",
    "designs_exercise",
}
"""Examples whose results are Part A answers: blocks show them only with ``show=inputs``."""
