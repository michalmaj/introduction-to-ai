"""Reference versions of what lessons 4.1–4.3 ask you to write.

Your ``task.py`` must not import this module.

Conventions (the same as in the lessons):

- a tour is a list of stop numbers 1…n, the dock (0) left out;
- tours are measured only with ``problem.tour_length``, which counts evaluations;
- every random choice uses the ``random.Random`` passed in.
"""

from __future__ import annotations

import math
import random
from collections.abc import Callable, Sequence

from introai.optimize.picking import TourProblem

Tour = list[int]


# --- 4.1: local search and simulated annealing -------------------------------------------


def two_opt(tour: Sequence[int], i: int, j: int) -> Tour:
    """A new tour with positions i…j (inclusive) reversed."""
    tour = list(tour)
    return tour[:i] + tour[i : j + 1][::-1] + tour[j + 1 :]


def best_neighbour(problem: TourProblem, tour: Sequence[int]) -> tuple[int, int] | None:
    """The 2-opt move to the shortest neighbour, if it is shorter than ``tour``.

    Moves are tried with i ascending, then j ascending; of equal moves the first
    is kept. Returns ``None`` at a local optimum.
    """
    best_length, best_move = problem.tour_length(tour), None
    n = len(tour)
    for i in range(n - 1):
        for j in range(i + 1, n):
            length = problem.tour_length(two_opt(tour, i, j))
            if length < best_length:
                best_length, best_move = length, (i, j)
    return best_move


def hill_climbing(problem: TourProblem, tour: Sequence[int]) -> Tour:
    """Steepest-ascent hill climbing with 2-opt moves; returns the local optimum reached."""
    tour = list(tour)
    while (move := best_neighbour(problem, tour)) is not None:
        tour = two_opt(tour, *move)
    return tour


def acceptance_probability(delta: float, temperature: float) -> float:
    """The probability of moving to a tour longer by ``delta`` at ``temperature`` > 0."""
    if delta <= 0:
        return 1.0
    return math.exp(-delta / temperature)


def simulated_annealing(
    problem: TourProblem,
    tour: Sequence[int],
    schedule: Callable[[int], float],
    rng: random.Random,
) -> Tour:
    """Simulated annealing with random 2-opt moves (AIMA Fig. 4.5, for minimisation).

    Returns the best tour seen, not the last one.
    """
    current = list(tour)
    current_length = problem.tour_length(current)
    best, best_length = current, current_length
    n = len(current)
    t = 1
    while True:
        temperature = schedule(t)
        if temperature == 0:
            return list(best)
        if n >= 2:
            i, j = sorted(rng.sample(range(n), 2))
            candidate = two_opt(current, i, j)
            length = problem.tour_length(candidate)
            delta = length - current_length
            if delta <= 0 or rng.random() < acceptance_probability(delta, temperature):
                current, current_length = candidate, length
                if current_length < best_length:
                    best, best_length = current, current_length
        t += 1


def swap(tour: Sequence[int], i: int, j: int) -> Tour:
    """A new tour with the stops at positions i and j exchanged."""
    tour = list(tour)
    tour[i], tour[j] = tour[j], tour[i]
    return tour


def random_restart_hill_climbing(
    problem: TourProblem, rng: random.Random, budget: int, neighbourhood: str = "2-opt"
) -> Tour:
    """Steepest climbs from random tours until ``budget`` evaluations are used.

    ``neighbourhood`` is ``"2-opt"`` or ``"swap"``. A climb that would overrun the
    budget stops where it is. Returns the best tour found.
    """
    moves = {"2-opt": two_opt, "swap": swap}
    if neighbourhood not in moves:
        raise ValueError(f"neighbourhood is '2-opt' or 'swap', not {neighbourhood!r}")
    move = moves[neighbourhood]
    n = problem.n
    per_step = n * (n - 1) // 2
    used = 0
    best, best_length = None, math.inf
    while used < budget:
        tour = problem.random_tour(rng)
        length = problem.tour_length(tour)
        used += 1
        while used + per_step <= budget:
            step_best, step_tour = length, None
            for i in range(n - 1):
                for j in range(i + 1, n):
                    candidate = move(tour, i, j)
                    candidate_length = problem.tour_length(candidate)
                    if candidate_length < step_best:
                        step_best, step_tour = candidate_length, candidate
            used += per_step
            if step_tour is None:
                break
            tour, length = step_tour, step_best
        if length < best_length:
            best, best_length = tour, length
        if used + per_step > budget:
            break
    return list(best)


# --- 4.2: genetic algorithm --------------------------------------------------------------


def order_crossover(p1: Sequence[int], p2: Sequence[int], i: int, j: int) -> Tour:
    """Order crossover (OX): keep p1[i…j]; fill the rest in p2's order, from j + 1 on."""
    n = len(p1)
    child: list[int | None] = [None] * n
    child[i : j + 1] = p1[i : j + 1]
    kept = set(p1[i : j + 1])
    rest = [gene for gene in list(p2[j + 1 :]) + list(p2[: j + 1]) if gene not in kept]
    for offset, gene in enumerate(rest):
        child[(j + 1 + offset) % n] = gene
    return child  # type: ignore[return-value]


def tournament(
    population: Sequence[Sequence[int]], lengths: Sequence[int], contestants: Sequence[int]
) -> Tour:
    """The contestant with the shortest tour; on ties the first in ``contestants``."""
    winner = contestants[0]
    for k in contestants[1:]:
        if lengths[k] < lengths[winner]:
            winner = k
    return list(population[winner])


def genetic_algorithm(
    problem: TourProblem,
    population_size: int,
    generations: int,
    rng: random.Random,
    mutation_rate: float = 0.2,
    tournament_size: int = 3,
) -> tuple[Tour, list[int]]:
    """A GA with tournament selection, OX, inversion mutation and one elite.

    Returns the best tour of the last population and ``history``, where
    ``history[g]`` is the best length in population g (0…generations).
    """
    n = problem.n
    population = [problem.random_tour(rng) for _ in range(population_size)]
    lengths = [problem.tour_length(tour) for tour in population]
    history = [min(lengths)]
    for _ in range(generations):
        elite = population[_best_index(lengths)]
        children = [list(elite)]
        while len(children) < population_size:
            a = tournament(population, lengths, rng.sample(range(population_size), tournament_size))
            b = tournament(population, lengths, rng.sample(range(population_size), tournament_size))
            i, j = sorted(rng.sample(range(n), 2))
            child = order_crossover(a, b, i, j)
            if rng.random() < mutation_rate:
                i, j = sorted(rng.sample(range(n), 2))
                child = two_opt(child, i, j)
            children.append(child)
        population = children
        lengths = [problem.tour_length(tour) for tour in population]
        history.append(min(lengths))
    return list(population[_best_index(lengths)]), history


def _best_index(lengths: Sequence[int]) -> int:
    return min(range(len(lengths)), key=lengths.__getitem__)


# --- 4.3: ant colony optimization --------------------------------------------------------


def transition_probabilities(
    problem: TourProblem,
    tau: Sequence[Sequence[float]],
    current: int,
    unvisited: Sequence[int],
    alpha: float,
    beta: float,
) -> dict[int, float]:
    """P(next = j) ∝ τ[current][j]^α · (1/d(current, j))^β over the unvisited stops."""
    weights = {
        j: tau[current][j] ** alpha * (1 / problem.distance(current, j)) ** beta for j in unvisited
    }
    total = sum(weights.values())
    return {j: weight / total for j, weight in weights.items()}


def construct_tour(
    problem: TourProblem,
    tau: Sequence[Sequence[float]],
    rng: random.Random,
    alpha: float,
    beta: float,
) -> Tour:
    """One ant's tour: from the dock, choose each next stop by the transition probabilities."""
    current, unvisited, tour = 0, list(range(1, problem.n + 1)), []
    while unvisited:
        probabilities = transition_probabilities(problem, tau, current, unvisited, alpha, beta)
        stops = list(probabilities)
        current = rng.choices(stops, weights=[probabilities[s] for s in stops])[0]
        tour.append(current)
        unvisited.remove(current)
    return tour


def update_pheromone(
    tau: list[list[float]],
    tours: Sequence[Sequence[int]],
    lengths: Sequence[int],
    rho: float,
    q: float,
) -> None:
    """Evaporate every entry by ρ, then let each ant add q/L on its edges, both ways."""
    for row in tau:
        for k in range(len(row)):
            row[k] *= 1 - rho
    for tour, length in zip(tours, lengths):
        stops = [0, *tour, 0]
        for a, b in zip(stops, stops[1:]):
            tau[a][b] += q / length
            tau[b][a] += q / length


def ant_colony(
    problem: TourProblem,
    ants: int,
    iterations: int,
    rng: random.Random,
    alpha: float = 1.0,
    beta: float = 3.0,
    rho: float = 0.2,
    q: float = 1.0,
    tau0: float = 1.0,
) -> tuple[Tour, list[int]]:
    """Ant System. Returns the best tour ever and the best length after each iteration."""
    tau = [[tau0] * (problem.n + 1) for _ in range(problem.n + 1)]
    best, best_length, history = None, math.inf, []
    for _ in range(iterations):
        tours = [construct_tour(problem, tau, rng, alpha, beta) for _ in range(ants)]
        lengths = [problem.tour_length(tour) for tour in tours]
        update_pheromone(tau, tours, lengths, rho, q)
        for tour, length in zip(tours, lengths):
            if length < best_length:
                best, best_length = tour, length
        history.append(best_length)
    return list(best), history


# --- 4.4: particle swarm optimization ----------------------------------------------------


def update_velocity(v, x, p, g, r1, r2, w, c1, c2) -> list[float]:
    """The new velocity: w·v + c1·r1·(p − x) + c2·r2·(g − x), dimension by dimension."""
    return [
        w * vd + c1 * r1d * (pd - xd) + c2 * r2d * (gd - xd)
        for vd, xd, pd, gd, r1d, r2d in zip(v, x, p, g, r1, r2)
    ]


def move(x, v, bounds) -> list[float]:
    """The new position x + v, clipped to the bounds."""
    return [min(hi, max(lo, xd + vd)) for xd, vd, (lo, hi) in zip(x, v, bounds)]


def pso(
    problem,
    particles: int,
    iterations: int,
    rng: random.Random,
    w: float = 0.7298,
    c1: float = 1.49618,
    c2: float = 1.49618,
) -> tuple[list[float], list[float]]:
    """Particle swarm optimization with a global best and asynchronous updates.

    Positions start uniform in the bounds and velocities at 0. In every iteration
    each particle draws r1 and then r2 (one number per dimension each), moves, is
    measured, and updates its own best and the swarm's best. Returns the swarm's
    best position and ``history``, the swarm's best cost after each iteration
    (0 = the initial swarm).
    """
    dim = problem.dim
    positions = [[rng.uniform(lo, hi) for lo, hi in problem.bounds] for _ in range(particles)]
    velocities = [[0.0] * dim for _ in range(particles)]
    bests = [list(x) for x in positions]
    best_costs = [problem.cost(x) for x in positions]
    k = min(range(particles), key=best_costs.__getitem__)
    swarm_best, swarm_cost = list(bests[k]), best_costs[k]
    history = [swarm_cost]
    for _ in range(iterations):
        for i in range(particles):
            r1 = [rng.random() for _ in range(dim)]
            r2 = [rng.random() for _ in range(dim)]
            velocities[i] = update_velocity(
                velocities[i], positions[i], bests[i], swarm_best, r1, r2, w, c1, c2
            )
            positions[i] = move(positions[i], velocities[i], problem.bounds)
            value = problem.cost(positions[i])
            if value < best_costs[i]:
                bests[i], best_costs[i] = list(positions[i]), value
                if value < swarm_cost:
                    swarm_best, swarm_cost = list(positions[i]), value
        history.append(swarm_cost)
    return swarm_best, history


def random_search(problem, rng: random.Random, evaluations: int) -> float:
    """The lowest cost among ``evaluations`` positions drawn uniformly from the bounds."""
    return min(
        problem.cost([rng.uniform(lo, hi) for lo, hi in problem.bounds]) for _ in range(evaluations)
    )


# --- 4.5: a genetic algorithm for the delivery schedule ----------------------------------


def placements(day, delivery) -> list[tuple[str, int]]:
    """The (ramp, start) pairs that keep the hours, cold and arrival rules."""
    return [
        (ramp.name, start)
        for ramp in day.ramps
        if ramp.refrigerated or not delivery.refrigerated
        for start in range(day.arrival(delivery), day.closes - delivery.duration + 1)
    ]


def random_schedule(day, rng: random.Random) -> dict:
    """Every delivery at a placement chosen uniformly at random with ``rng``."""
    return {d.name: rng.choice(placements(day, d)) for d in day.deliveries}


def waiting(day, schedule) -> int:
    """The total waiting of the trucks: Σ (start − arrival)."""
    return sum(schedule[d.name][1] - day.arrival(d) for d in day.deliveries)


def conflicts(day, schedule) -> int:
    """How many pairs break the ramp, forklift or order rule (intervals [s, s + d))."""
    placed = [(d, *schedule[d.name]) for d in day.deliveries]
    count = 0
    for i, (a, ramp_a, start_a) in enumerate(placed):
        for b, ramp_b, start_b in placed[i + 1 :]:
            overlap = start_a < start_b + b.duration and start_b < start_a + a.duration
            if ramp_a == ramp_b and overlap:
                count += 1
            if a.forklift is not None and a.forklift == b.forklift and overlap:
                count += 1
    for first, second in day.precedence:
        if schedule[first][1] + day.delivery(first).duration > schedule[second][1]:
            count += 1
    return count


def schedule_cost(day, schedule, weight: float) -> float:
    """weight · conflicts + waiting."""
    return weight * conflicts(day, schedule) + waiting(day, schedule)


def uniform_crossover(a: dict, b: dict, rng: random.Random) -> dict:
    """A new schedule: each delivery's gene from ``a`` (draw < 0.5) or from ``b``."""
    return {name: (a[name] if rng.random() < 0.5 else b[name]) for name in a}


def mutate_schedule(day, schedule: dict, rng: random.Random, rate: float) -> dict:
    """A new schedule: each delivery, with probability ``rate``, at a random placement."""
    child = dict(schedule)
    for d in day.deliveries:
        if rng.random() < rate:
            child[d.name] = rng.choice(placements(day, d))
    return child


def schedule_ga(
    day,
    rng: random.Random,
    population_size: int = 100,
    generations: int = 200,
    mutation_rate: float = 0.1,
    weight: float = 10,
    tournament_size: int = 3,
) -> tuple[dict, list[float]]:
    """A GA for the delivery day: tournaments, uniform crossover, mutation, one elite."""
    population = [random_schedule(day, rng) for _ in range(population_size)]
    costs = [schedule_cost(day, s, weight) for s in population]
    history = [min(costs)]
    for _ in range(generations):
        children = [population[costs.index(min(costs))]]
        while len(children) < population_size:
            a = population[
                min(rng.sample(range(population_size), tournament_size), key=costs.__getitem__)
            ]
            b = population[
                min(rng.sample(range(population_size), tournament_size), key=costs.__getitem__)
            ]
            children.append(mutate_schedule(day, uniform_crossover(a, b, rng), rng, mutation_rate))
        population = children
        costs = [schedule_cost(day, s, weight) for s in population]
        history.append(min(costs))
    return population[costs.index(min(costs))], history
