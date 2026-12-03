"""Small examples for the lessons of module 4: worked examples and Part A exercises.

Every factory returns a fresh object, so an example can be changed (for example a
pheromone table updated in place) without affecting the next call.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace

from introai.csp.schedule import DAYS_DIR, DeliveryDay
from introai.optimize.nfl import all_functions, is_decreasing, is_increasing
from introai.optimize.picking import DistanceTable, PickingProblem, TourProblem, picking_warehouse


@dataclass
class TwoOptExample:
    """A problem and the tour a climb starts from."""

    problem: TourProblem
    start: list[int]


@dataclass
class CrossoverExample:
    p1: list[int]
    p2: list[int]
    i: int
    j: int


@dataclass
class TournamentExample:
    lengths: list[int]
    contestants: list[list[int]]


@dataclass
class RouletteExample:
    lengths: list[int]


@dataclass
class TransitionExample:
    problem: TourProblem
    tau: list[list[float]]
    current: int
    unvisited: list[int]
    alpha: float
    beta: float


@dataclass
class PheromoneExample:
    tau: list[list[float]]
    tours: list[list[int]]
    lengths: list[int]
    rho: float
    q: float


def _on_map(cells) -> PickingProblem:
    return PickingProblem(picking_warehouse(), cells)


def two_opt_worked() -> TwoOptExample:
    """Four stops near the dock; the lesson climbs from [1, 2, 3, 4] in two steps."""
    return TwoOptExample(_on_map([(10, 10), (8, 1), (7, 4), (15, 7)]), [1, 2, 3, 4])


def two_opt_exercise() -> TwoOptExample:
    """Part A of lesson 4.1."""
    return TwoOptExample(_on_map([(12, 13), (15, 7), (9, 4), (9, 10)]), [1, 2, 3, 4])


def ties_table() -> TwoOptExample:
    """Two 2-opt moves tie for the shortest neighbour: (0, 1) and (1, 2)."""
    rows = [
        [0, 4, 3, 9, 7],
        [4, 0, 5, 5, 9],
        [3, 5, 0, 9, 4],
        [9, 5, 9, 0, 9],
        [7, 9, 4, 9, 0],
    ]
    return TwoOptExample(DistanceTable(rows), [1, 2, 3, 4])


def annealing_trap() -> TwoOptExample:
    """Every 2-opt neighbour of the start is longer, except the full reversal.

    The table breaks the triangle inequality on purpose: a search that never
    accepts a longer tour cannot leave the start, but the shortest tour is 2 shorter.
    """
    rows = [
        [0, 3, 5, 1, 6, 2],
        [3, 0, 5, 8, 4, 4],
        [5, 5, 0, 3, 3, 8],
        [1, 8, 3, 0, 1, 6],
        [6, 4, 3, 1, 0, 4],
        [2, 4, 8, 6, 4, 0],
    ]
    return TwoOptExample(DistanceTable(rows), [1, 2, 3, 4, 5])


def ox_worked() -> CrossoverExample:
    return CrossoverExample([1, 2, 3, 4, 5, 6, 7, 8], [8, 6, 4, 2, 7, 5, 3, 1], 3, 5)


def ox_exercise() -> CrossoverExample:
    """Part A of lesson 4.2: OX(p1, p2) and OX(p2, p1) with the same cut points."""
    return CrossoverExample([3, 7, 1, 8, 2, 6, 4, 5], [6, 1, 5, 2, 8, 4, 7, 3], 2, 4)


def tournament_exercise() -> TournamentExample:
    """Part A of lesson 4.2: the winner of each tournament (indices into the population)."""
    return TournamentExample([58, 44, 61, 44, 70, 52], [[0, 2, 5], [4, 3, 1], [2, 4]])


def roulette_exercise() -> RouletteExample:
    """Part A of lesson 4.2: selection probabilities with fitness 1/L."""
    return RouletteExample([20, 25, 40, 50])


def _tau(size: int, values: dict[tuple[int, int], float]) -> list[list[float]]:
    tau = [[1.0] * size for _ in range(size)]
    for (a, b), value in values.items():
        tau[a][b] = tau[b][a] = value
    return tau


def transition_worked() -> TransitionExample:
    problem = two_opt_worked().problem
    tau = _tau(5, {(2, 1): 3.0, (2, 3): 1.0, (2, 4): 0.5})
    return TransitionExample(problem, tau, 2, [1, 3, 4], 1.0, 2.0)


def transition_exercise() -> TransitionExample:
    """Part A of lesson 4.3: the first step of an ant from the dock."""
    problem = two_opt_exercise().problem
    tau = _tau(5, {(0, 1): 2.0, (0, 2): 1.0, (0, 3): 1.0, (0, 4): 4.0})
    return TransitionExample(problem, tau, 0, [1, 2, 3, 4], 1.0, 2.0)


def pheromone_worked() -> PheromoneExample:
    tau = _tau(4, {(0, 1): 0.8, (0, 2): 1.2, (0, 3): 0.4, (1, 2): 0.6, (1, 3): 1.0, (2, 3): 2.0})
    return PheromoneExample(tau, [[1, 2, 3], [3, 1, 2]], [16, 20], 0.25, 1.0)


def pheromone_exercise() -> PheromoneExample:
    """Part A of lesson 4.3: the pheromone after one ant (the dock and three stops)."""
    tau = _tau(4, {(0, 1): 1.0, (0, 2): 0.5, (0, 3): 2.0, (1, 2): 1.5, (1, 3): 1.0, (2, 3): 0.5})
    return PheromoneExample(tau, [[2, 1, 3]], [20], 0.5, 1.0)


@dataclass
class PSOExample:
    """One particle's step: position, velocity, own best, swarm best and the drawn numbers."""

    x: list[float]
    v: list[float]
    p: list[float]
    g: list[float]
    r1: list[float]
    r2: list[float]
    w: float
    c1: float
    c2: float
    bounds: list[tuple[float, float]]


@dataclass
class ScheduleExample:
    day: DeliveryDay
    schedule: dict
    weight: float


@dataclass
class ScheduleCrossoverExample:
    day: DeliveryDay
    p: dict
    q: dict
    draws: list[float]
    weight: float


@dataclass
class NFLExample:
    """Fixed probe orders on all functions from 3 points to the values 0/1 (lesson 4.7).

    Points are numbered from 0 here; the lesson numbers them 1, 2, 3. ``m`` evaluations
    per run; ``class_name`` names the class of functions the lesson averages over too.
    """

    algorithms: dict[str, list[int]]
    class_name: str
    n: int = 3
    k: int = 2
    m: int = 2

    @property
    def functions(self) -> list[tuple[int, ...]]:
        return all_functions(self.n, self.k)

    def members(self) -> list[tuple[int, ...]]:
        """The functions of the class ``class_name``."""
        test = {"increasing": is_increasing, "decreasing": is_decreasing}[self.class_name]
        return [f for f in self.functions if test(f)]


_HALL_BOUNDS = [(0, 20.0), (0, 12.0)]


def pso_worked() -> PSOExample:
    return PSOExample(
        [3.0, 5.0], [0.5, -1.0], [4.0, 4.0], [6.0, 7.0], [0.5, 0.25], [0.1, 0.4],
        0.7, 1.0, 2.0, _HALL_BOUNDS,
    )  # fmt: skip


def pso_exercise() -> PSOExample:
    """Part A of lesson 4.4: one step of a particle near the hall's wall."""
    return PSOExample(
        [4.0, 11.0], [1.0, 2.0], [5.0, 12.0], [8.0, 12.0], [0.4, 0.5], [0.2, 0.6],
        0.5, 1.5, 1.5, _HALL_BOUNDS,
    )  # fmt: skip


def mini_with_arrivals() -> DeliveryDay:
    """The mini day of lesson 3.4 with trucks arriving at 8 (A), 9 (B) and 8 (C)."""
    mini = DeliveryDay.from_file(DAYS_DIR / "mini.toml")
    arrives = {"A": 8, "B": 9, "C": 8}
    deliveries = tuple(replace(d, arrives=arrives[d.name]) for d in mini.deliveries)
    return replace(mini, deliveries=deliveries)


def schedule_worked() -> ScheduleExample:
    return ScheduleExample(
        mini_with_arrivals(), {"A": ("R1", 8), "B": ("R2", 9), "C": ("R2", 9)}, 10
    )


def schedule_exercise() -> ScheduleExample:
    """Part A of lesson 4.5: conflicts, waiting and cost of one schedule."""
    return ScheduleExample(
        mini_with_arrivals(), {"A": ("R1", 9), "B": ("R2", 9), "C": ("R2", 10)}, 10
    )


def crossover_exercise() -> ScheduleCrossoverExample:
    """Part A of lesson 4.5: the child of two schedules for given draws."""
    return ScheduleCrossoverExample(
        mini_with_arrivals(),
        {"A": ("R1", 9), "B": ("R2", 9), "C": ("R2", 10)},
        {"A": ("R1", 8), "B": ("R2", 11), "C": ("R1", 10)},
        [0.7, 0.2, 0.5],
        10,
    )


def nfl_worked() -> NFLExample:
    """The worked example of lesson 4.7: point 3, then point 2."""
    return NFLExample({"right": [2, 1]}, "increasing")


def nfl_exercise() -> NFLExample:
    """Part A of lesson 4.7: "1, then 2" and "1, then 3"."""
    return NFLExample({"left": [0, 1], "jump": [0, 2]}, "decreasing")


OPTIMIZE_EXAMPLES: dict[str, Callable[[], object]] = {
    "two_opt_worked": two_opt_worked,
    "two_opt_exercise": two_opt_exercise,
    "ties_table": ties_table,
    "annealing_trap": annealing_trap,
    "ox_worked": ox_worked,
    "ox_exercise": ox_exercise,
    "tournament_exercise": tournament_exercise,
    "roulette_exercise": roulette_exercise,
    "transition_worked": transition_worked,
    "transition_exercise": transition_exercise,
    "pheromone_worked": pheromone_worked,
    "pheromone_exercise": pheromone_exercise,
    "pso_worked": pso_worked,
    "pso_exercise": pso_exercise,
    "schedule_worked": schedule_worked,
    "schedule_exercise": schedule_exercise,
    "crossover_exercise": crossover_exercise,
    "nfl_worked": nfl_worked,
    "nfl_exercise": nfl_exercise,
}

OPTIMIZE_EXERCISES = {
    "two_opt_exercise",
    "ox_exercise",
    "tournament_exercise",
    "roulette_exercise",
    "transition_exercise",
    "pheromone_exercise",
    "pso_exercise",
    "schedule_exercise",
    "crossover_exercise",
    "nfl_exercise",
}
