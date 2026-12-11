import random

import pytest

from introai.reinforcement.hall import (
    ACTIONS,
    PUDDLES_DIR,
    SPLASH,
    Hall,
    HallMap,
    Outcome,
    load_hall,
)

STRIP = """\
############
#..........#
#..........#
#R........D#
#WWWWWWWWWW#
############
"""

ROOM = """\
######
#R.~.#
#.W..#
#...D#
######
"""


def by_next(outcomes):
    merged = {}
    for o in outcomes:
        key = (o.next_state, o.reward, o.done)
        merged[key] = merged.get(key, 0.0) + o.probability
    return merged


def test_strip_file_matches_the_plan():
    assert (PUDDLES_DIR / "strip.txt").read_text(encoding="utf-8") == STRIP
    hall = load_hall("strip")
    assert hall.start == (3, 1)
    assert hall.dock == (3, 10)
    assert hall.map.puddles == frozenset((4, c) for c in range(1, 11))
    assert len(hall.states) == 30
    assert SPLASH == 50


def test_load_hall_falls_back_to_the_module_2_maps():
    hall = load_hall("small")
    assert hall.map.puddles == frozenset()
    assert hall.start == (1, 1)
    assert len(hall.states) == 12


def test_the_map_reads_puddles_and_slow_zones():
    m = HallMap.from_text(ROOM)
    assert m.puddles == frozenset({(2, 2)})
    assert m.slow == frozenset({(1, 3)})
    assert m.start == (1, 1) and m.dock == (3, 4)
    assert m.rows == 5 and m.cols == 6
    assert (0, 0) in m.walls


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("#####\n#RXD#\n#####\n", "unknown character 'X' at line 2, column 3"),
        ("#####\n#R.D#\n####\n", "line 3 has 4 characters, expected 5"),
        ("#####\n#R.W#\n#####\n", "exactly one 'D'"),
        ("", "map is empty"),
    ],
)
def test_the_map_reports_errors_like_module_2(text, message):
    with pytest.raises(ValueError, match=message):
        HallMap.from_text(text)


def test_the_map_tolerates_a_bom_and_blank_lines():
    m = HallMap.from_text("﻿\n" + ROOM.replace("\n", "\r\n") + "\n\n")
    assert m.puddles == frozenset({(2, 2)})


def test_states_exclude_walls_and_puddles():
    hall = Hall(HallMap.from_text(ROOM))
    assert (2, 2) not in hall.states
    assert (3, 4) in hall.states
    assert hall.states == sorted(hall.states)
    assert hall.actions == ACTIONS == ("N", "E", "S", "W")
    assert hall.is_terminal((3, 4))
    assert hall.is_terminal((2, 2))
    assert not hall.is_terminal((1, 1))


def test_outcomes_without_slip():
    hall = Hall(HallMap.from_text(ROOM))
    assert hall.outcomes((1, 1), "E") == [Outcome(1.0, (1, 2), -1, False)]
    assert hall.outcomes((1, 2), "E") == [Outcome(1.0, (1, 3), -3, False)]
    assert hall.outcomes((1, 1), "N") == [Outcome(1.0, (1, 1), -1, False)]
    assert hall.outcomes((1, 2), "S") == [Outcome(1.0, (2, 2), -SPLASH, True)]
    assert hall.outcomes((3, 3), "E") == [Outcome(1.0, (3, 4), -1, True)]


def test_a_bump_costs_one_even_in_a_slow_zone():
    hall = Hall(HallMap.from_text(ROOM))
    assert hall.outcomes((1, 3), "N") == [Outcome(1.0, (1, 3), -1, False)]


def test_outcomes_with_slip_along_a_wall():
    hall = Hall(HallMap.from_text(ROOM), slip=0.1, splash=30)
    got = by_next(hall.outcomes((1, 1), "E"))
    assert got == pytest.approx(
        {((1, 2), -1, False): 0.8, ((1, 1), -1, False): 0.1, ((2, 1), -1, False): 0.1}
    )
    got = by_next(hall.outcomes((1, 2), "E"))
    assert got == pytest.approx(
        {((1, 3), -3, False): 0.8, ((1, 2), -1, False): 0.1, ((2, 2), -30, True): 0.1}
    )


def test_outcomes_merge_equal_results():
    hall = Hall(HallMap.from_text(ROOM), slip=0.1)
    out = hall.outcomes((1, 1), "N")  # N and W both bump, E slides
    assert len(out) == 2
    assert by_next(out) == pytest.approx({((1, 1), -1, False): 0.9, ((1, 2), -1, False): 0.1})


def test_probabilities_sum_to_one_everywhere():
    for slip in (0.0, 0.05, 0.2, 0.5):
        hall = Hall(load_hall("strip").map, slip=slip)
        for s in hall.states:
            for a in hall.actions:
                out = hall.outcomes(s, a)
                assert sum(o.probability for o in out) == pytest.approx(1.0)
                assert all(o.probability > 0 for o in out)


def test_bad_slip_and_actions_are_rejected():
    m = HallMap.from_text(ROOM)
    with pytest.raises(ValueError, match="slip"):
        Hall(m, slip=0.6)
    with pytest.raises(ValueError, match="slip"):
        Hall(m, slip=-0.1)
    with pytest.raises(ValueError, match="action"):
        Hall(m).outcomes((1, 1), "PICK")


def test_step_follows_the_outcomes():
    hall = Hall(HallMap.from_text(ROOM), slip=0.2)
    rng = random.Random(7)
    counts = {}
    for _ in range(20_000):
        hall.reset()
        hall._state = (1, 2)
        result = hall.step("E", rng)
        counts[result] = counts.get(result, 0) + 1
    expected = by_next(hall.outcomes((1, 2), "E"))
    assert set(counts) == set(expected)
    for key, p in expected.items():
        assert counts[key] / 20_000 == pytest.approx(p, abs=0.015)


def test_an_episode_runs_from_reset_to_done():
    hall = Hall(HallMap.from_text(ROOM))
    rng = random.Random(0)
    assert hall.reset() == (1, 1)
    assert hall.step("S", rng) == ((2, 1), -1, False)
    assert hall.step("S", rng) == ((3, 1), -1, False)
    for expected in ((3, 2), (3, 3)):
        assert hall.step("E", rng) == (expected, -1, False)
    assert hall.step("E", rng) == ((3, 4), -1, True)
    with pytest.raises(RuntimeError, match="reset"):
        hall.step("N", rng)
    assert hall.reset() == (1, 1)


def test_step_needs_a_reset_first():
    with pytest.raises(RuntimeError, match="reset"):
        Hall(HallMap.from_text(ROOM)).step("E", random.Random(0))


def test_step_draws_one_number_per_step():
    hall = Hall(HallMap.from_text(ROOM))
    rng = random.Random(9)
    hall.reset()
    hall.step("E", rng)
    hall.step("W", rng)
    check = random.Random(9)
    check.random()
    check.random()
    assert rng.random() == check.random()
