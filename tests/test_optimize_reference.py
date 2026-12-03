import math
import random

import pytest

from introai.optimize import (
    SMALL_ORDER_OPTIMUM,
    DistanceTable,
    exponential_schedule,
    large_order,
    small_order,
)
from introai.optimize.exact import brute_force
from introai.optimize.examples import OPTIMIZE_EXAMPLES, OPTIMIZE_EXERCISES
from introai.optimize.reference import (
    acceptance_probability,
    ant_colony,
    best_neighbour,
    construct_tour,
    genetic_algorithm,
    hill_climbing,
    order_crossover,
    random_restart_hill_climbing,
    simulated_annealing,
    tournament,
    transition_probabilities,
    two_opt,
    update_pheromone,
)
from introai.trace import record

OPT = SMALL_ORDER_OPTIMUM


def example(name):
    return OPTIMIZE_EXAMPLES[name]()


def climb_moves(problem, tour):
    moves = []
    while (move := best_neighbour(problem, tour)) is not None:
        moves.append(move)
        tour = two_opt(tour, *move)
    return moves, tour


# --- local search ------------------------------------------------------------------------


def test_two_opt_reverses_positions_i_to_j():
    tour = [1, 2, 3, 4, 5, 6]
    assert two_opt(tour, 1, 3) == [1, 4, 3, 2, 5, 6]
    assert two_opt(tour, 0, 5) == [6, 5, 4, 3, 2, 1]
    assert two_opt(tour, 4, 5) == [1, 2, 3, 4, 6, 5]
    assert tour == [1, 2, 3, 4, 5, 6]


def test_worked_climb():
    ex = example("two_opt_worked")
    assert ex.problem.tour_length(ex.start) == 52
    moves, end = climb_moves(ex.problem, ex.start)
    assert moves == [(0, 2), (0, 1)]
    assert end == [2, 3, 1, 4]
    assert ex.problem.tour_length(end) == 40 == brute_force(ex.problem)


def test_exercise_answers():
    ex = example("two_opt_exercise")
    lengths = {
        (i, j): ex.problem.tour_length(two_opt(ex.start, i, j))
        for i in range(3)
        for j in range(i + 1, 4)
    }
    assert ex.problem.tour_length(ex.start) == 62
    assert lengths == {(0, 1): 56, (0, 2): 52, (0, 3): 62, (1, 2): 62, (1, 3): 48, (2, 3): 56}
    moves, end = climb_moves(ex.problem, ex.start)
    assert moves == [(1, 3), (0, 2)]
    assert end == [3, 4, 1, 2]
    assert ex.problem.tour_length(end) == 44 == brute_force(ex.problem)


def test_ties_keep_the_first_move():
    ex = example("ties_table")
    lengths = [ex.problem.tour_length(two_opt(ex.start, i, j)) for i, j in [(0, 1), (1, 2)]]
    assert ex.problem.tour_length(ex.start) == 34
    assert lengths == [29, 29]
    assert best_neighbour(ex.problem, ex.start) == (0, 1)


def test_annealing_trap_facts():
    ex = example("annealing_trap")
    problem, start = ex.problem, ex.start
    assert problem.tour_length(start) == 18
    assert brute_force(problem) == 16
    n = len(start)
    for i in range(n - 1):
        for j in range(i + 1, n):
            length = problem.tour_length(two_opt(start, i, j))
            assert length == 18 if (i, j) == (0, n - 1) else length >= 19
    hits = sum(
        problem.tour_length(
            simulated_annealing(
                problem, start, exponential_schedule(10, 0.01, 500), random.Random(seed)
            )
        )
        == 16
        for seed in range(20)
    )
    assert hits == 20


def test_hill_climbing_ends_at_a_local_optimum():
    problem = small_order()
    for seed in range(5):
        start = problem.random_tour(random.Random(seed))
        end = hill_climbing(problem, start)
        assert best_neighbour(problem, end) is None
        assert problem.tour_length(end) <= problem.tour_length(start)


def test_acceptance_probability():
    assert acceptance_probability(-3, 2) == 1.0
    assert acceptance_probability(0, 2) == 1.0
    values = [acceptance_probability(d, t) for d, t in [(4, 10), (4, 2), (12, 10)]]
    assert values == pytest.approx([0.6703, 0.1353, 0.3012], abs=5e-5)
    assert acceptance_probability(1000, 1e-3) == 0.0


def test_annealing_stops_at_zero_temperature_and_returns_the_best():
    problem = small_order()
    start = problem.random_tour(random.Random(0))
    assert simulated_annealing(problem, start, exponential_schedule(5, 0, 1), random.Random(0)) == (
        start
    )
    with record(kinds={"evaluate"}) as trace:
        hot = exponential_schedule(50, 0, 200)
        best = simulated_annealing(problem, start, hot, random.Random(1))
    lengths = [e.data["length"] for e in trace.of_kind("evaluate")]
    assert len(lengths) == 200
    assert problem.tour_length(best) == min(lengths)


def test_annealing_finds_the_small_order_optimum():
    problem = small_order()
    hits = 0
    for seed in range(10):
        start = problem.random_tour(random.Random(seed))
        end = simulated_annealing(
            problem, start, exponential_schedule(10, 0.002, 3000), random.Random(seed)
        )
        hits += problem.tour_length(end) == OPT
    assert hits == 10


def test_random_restarts_respect_the_budget():
    problem = small_order()
    with record(kinds={"evaluate"}, keep=False) as trace:
        best = random_restart_hill_climbing(problem, random.Random(0), 20000)
    assert trace.count("evaluate") <= 20000
    assert problem.tour_length(best) == OPT
    swap = random_restart_hill_climbing(problem, random.Random(0), 2000, neighbourhood="swap")
    assert sorted(swap) == list(range(1, 13))
    with pytest.raises(ValueError, match="neighbourhood"):
        random_restart_hill_climbing(problem, random.Random(0), 100, neighbourhood="3-opt")


# --- genetic algorithm -------------------------------------------------------------------


def test_order_crossover_examples():
    worked = example("ox_worked")
    assert order_crossover(worked.p1, worked.p2, worked.i, worked.j) == [8, 2, 7, 4, 5, 6, 3, 1]
    ex = example("ox_exercise")
    assert order_crossover(ex.p1, ex.p2, ex.i, ex.j) == [6, 5, 1, 8, 2, 4, 7, 3]
    assert order_crossover(ex.p2, ex.p1, ex.i, ex.j) == [7, 1, 5, 2, 8, 6, 4, 3]
    assert order_crossover(ex.p1, ex.p2, 0, 7) == ex.p1
    assert order_crossover([1, 2, 3, 4], [4, 3, 2, 1], 2, 3) == [2, 1, 3, 4]


def test_tournament_and_roulette_examples():
    ex = example("tournament_exercise")
    population = [[k] for k in range(len(ex.lengths))]
    winners = [tournament(population, ex.lengths, c)[0] for c in ex.contestants]
    assert winners == [5, 3, 2]
    roulette = example("roulette_exercise")
    weights = [1 / length for length in roulette.lengths]
    assert [w / sum(weights) for w in weights] == pytest.approx(
        [0.3704, 0.2963, 0.1852, 0.1481], abs=5e-5
    )


def test_genetic_algorithm_history_and_quality():
    problem = small_order()
    within, hits = 0, 0
    for seed in range(10):
        best, history = genetic_algorithm(problem, 60, 150, random.Random(seed), mutation_rate=0.5)
        assert len(history) == 151
        assert all(b <= a for a, b in zip(history, history[1:]))
        assert problem.tour_length(best) == history[-1]
        within += history[-1] <= 130
        hits += history[-1] == OPT
    assert within == 10
    assert hits >= 9


def test_genetic_algorithm_is_reproducible():
    problem = small_order()
    first = genetic_algorithm(problem, 20, 10, random.Random(3))
    assert genetic_algorithm(problem, 20, 10, random.Random(3)) == first


# --- ant colony --------------------------------------------------------------------------


def test_transition_examples():
    worked = example("transition_worked")
    probs = transition_probabilities(
        worked.problem, worked.tau, worked.current, worked.unvisited, worked.alpha, worked.beta
    )
    assert probs == pytest.approx({1: 0.3661, 3: 0.5729, 4: 0.0610}, abs=5e-5)
    ex = example("transition_exercise")
    probs = transition_probabilities(
        ex.problem, ex.tau, ex.current, ex.unvisited, ex.alpha, ex.beta
    )
    assert probs == pytest.approx({1: 0.1451, 2: 0.3790, 3: 0.1857, 4: 0.2902}, abs=5e-5)


def test_pheromone_examples():
    ex = example("pheromone_exercise")
    update_pheromone(ex.tau, ex.tours, ex.lengths, ex.rho, ex.q)
    after = {(a, b): ex.tau[a][b] for a in range(4) for b in range(a + 1, 4)}
    assert after == pytest.approx(
        {(0, 1): 0.5, (0, 2): 0.30, (0, 3): 1.05, (1, 2): 0.80, (1, 3): 0.55, (2, 3): 0.25}
    )
    assert all(ex.tau[a][b] == ex.tau[b][a] for a in range(4) for b in range(4))
    worked = example("pheromone_worked")
    update_pheromone(worked.tau, worked.tours, worked.lengths, worked.rho, worked.q)
    after = {(a, b): worked.tau[a][b] for a in range(4) for b in range(a + 1, 4)}
    assert after == pytest.approx(
        {(0, 1): 0.6625, (0, 2): 0.95, (0, 3): 0.4125, (1, 2): 0.5625, (1, 3): 0.8, (2, 3): 1.5625}
    )


def test_construct_tour_follows_the_probabilities():
    problem = small_order()
    tau = [[1.0] * 13 for _ in range(13)]
    tau[0][3] = tau[3][0] = 4.0
    tau[0][7] = tau[7][0] = 2.0
    probs = transition_probabilities(problem, tau, 0, list(range(1, 13)), 1.0, 3.0)
    counts = {}
    for seed in range(2000):
        tour = construct_tour(problem, tau, random.Random(seed), 1.0, 3.0)
        assert sorted(tour) == list(range(1, 13))
        counts[tour[0]] = counts.get(tour[0], 0) + 1
    assert max(abs(counts.get(k, 0) / 2000 - p) for k, p in probs.items()) < 0.02


def test_ant_colony_history_and_quality():
    problem = small_order()
    hits = 0
    for seed in range(10):
        best, history = ant_colony(problem, 20, 50, random.Random(seed))
        assert len(history) == 50
        assert all(b <= a for a, b in zip(history, history[1:]))
        assert problem.tour_length(best) == history[-1]
        hits += history[-1] == OPT
    assert hits == 10


def test_examples_registry():
    assert OPTIMIZE_EXERCISES == {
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
    assert OPTIMIZE_EXERCISES <= set(OPTIMIZE_EXAMPLES)
    first, second = example("pheromone_exercise"), example("pheromone_exercise")
    assert first.tau is not second.tau


def test_large_order_is_slow_for_exact_search_but_fine_for_local_search():
    problem = large_order()
    assert problem.n == 40
    best = simulated_annealing(
        problem,
        problem.random_tour(random.Random(0)),
        exponential_schedule(20, 5 / 20000, 20000),
        random.Random(0),
    )
    assert problem.tour_length(best) <= 212
    assert math.isfinite(problem.tour_length(best))


def test_distance_table_tours_work_with_the_reference():
    problem = DistanceTable([[0, 2, 9], [2, 0, 4], [9, 4, 0]])
    assert hill_climbing(problem, [2, 1]) in ([1, 2], [2, 1])
