import math

import pytest

from introai.games import CHANCE, SLIPPERY_TIC_TAC_TOE, AgainstRandom, SlipperyKInARow
from introai.games.core import StochasticGame
from introai.games.examples import TIC_TAC_TOE_POSITIONS
from introai.games.kinarow import TIC_TAC_TOE
from introai.trace import record

GAME = SLIPPERY_TIC_TAC_TOE


def reachable(game, start):
    """Every state, decision or chance, reachable from ``start``."""
    seen, stack = set(), [start]
    while stack:
        state = stack.pop()
        if state in seen:
            continue
        seen.add(state)
        if not game.is_terminal(state):
            stack += [game.result(state, a) for a in game.actions(state)]
    return seen


def test_the_lesson_game_is_tic_tac_toe_with_p_0_2():
    assert isinstance(GAME, SlipperyKInARow) and isinstance(GAME, StochasticGame)
    assert (GAME.m, GAME.n, GAME.k, GAME.p) == (3, 3, 3, 0.2)
    assert repr(GAME) == "SlipperyKInARow(3, 3, 3, p=0.2)"
    assert GAME.initial == ("...", "...", "...")


@pytest.mark.parametrize("p", [-0.1, 1.5])
def test_impossible_probabilities_are_rejected(p):
    with pytest.raises(ValueError, match="probability"):
        SlipperyKInARow(p=p)


def test_a_move_aims_the_mark_and_chance_moves_next():
    state = GAME.result(("X..", ".O.", "..."), (2, 2))
    assert state == ("X..", ".O.", "..x")
    assert GAME.to_move(state) == CHANCE
    assert GAME.to_move(GAME.from_rows(["X..", ".O.", "..."])) == "X"
    assert GAME.to_move(("X..", ".o.", "...")) == CHANCE


@pytest.mark.parametrize(
    "start",
    [TIC_TAC_TOE_POSITIONS["block"], TIC_TAC_TOE_POSITIONS["fork"], ("XOX", "OO.", "X..")],
    ids=["block", "fork", "three_empty"],
)
def test_slip_probabilities_sum_to_one(start):
    chance_states = [s for s in reachable(GAME, start) if GAME.to_move(s) == CHANCE]
    assert chance_states
    for state in chance_states:
        outcomes = GAME.actions(state)
        probabilities = [GAME.probability(state, r) for r in outcomes]
        assert all(0 < p <= 1 for p in probabilities), state
        assert math.isclose(sum(probabilities), 1, abs_tol=1e-12), state


def test_slip_lands_where_aimed_with_one_minus_p():
    state = ("X..", ".O.", "..x")
    outcomes = GAME.actions(state)
    assert outcomes == [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]
    assert GAME.probability(state, (2, 2)) == pytest.approx(0.8)
    for cell in outcomes[:-1]:
        assert GAME.probability(state, cell) == pytest.approx(0.2 / 6)
    assert GAME.result(state, (2, 2)) == ("X..", ".O.", "..X")
    assert GAME.result(state, (0, 1)) == ("XX.", ".O.", "...")


def test_last_free_cell_cannot_slip():
    state = GAME.result(("XOX", "OXO", "OX."), (2, 2))
    assert state == ("XOX", "OXO", "OXx")
    assert GAME.actions(state) == [(2, 2)]
    assert GAME.probability(state, (2, 2)) == 1
    final = GAME.result(state, (2, 2))
    assert GAME.is_terminal(final) and GAME.utility(final, "X") == 1


def test_chance_state_is_not_terminal():
    full_but_in_the_air = ("XOX", "OXO", "OXx")
    assert not GAME.is_terminal(full_but_in_the_air)
    assert GAME.is_terminal(("XOX", "OXO", "OXX"))


@pytest.mark.parametrize("p, outcomes", [(0.0, [(0, 1)]), (0.5, [(0, 1), (0, 2)]), (1.0, [(0, 2)])])
def test_outcomes_with_probability_zero_are_left_out(p, outcomes):
    game = SlipperyKInARow(p=p)
    state = ("Xo.", "XOX", "OXO")
    assert game.actions(state) == outcomes
    assert sum(game.probability(state, r) for r in outcomes) == pytest.approx(1)


def test_probability_is_defined_only_at_chance_nodes_and_for_outcomes():
    with pytest.raises(ValueError, match="chance"):
        GAME.probability(("X..", ".O.", "..."), (0, 1))
    with pytest.raises(ValueError, match="outcome"):
        GAME.probability(("X..", ".O.", "..x"), (0, 0))


@pytest.mark.parametrize(
    "state, action",
    [
        (("X..", ".O.", "..."), (0, 0)),
        (("X..", ".O.", "..."), (3, 0)),
        (("X..", ".O.", "..x"), (1, 1)),
    ],
    ids=["occupied", "off_the_board", "not_an_outcome"],
)
def test_result_rejects_illegal_moves(state, action):
    with pytest.raises(ValueError):
        GAME.result(state, action)


def test_from_rows_rejects_lower_case():
    with pytest.raises(ValueError):
        GAME.from_rows(["x..", "...", "..."])
    assert GAME.from_rows(["X..", "...", "..."]) == ("X..", "...", "...")


def test_both_kinds_of_result_are_reported():
    with record(kinds={"result"}) as trace:
        GAME.result(GAME.result(GAME.initial, (1, 1)), (1, 1))
    assert [e.data["state"] for e in trace.events] == [
        ("...", "...", "..."),
        ("...", ".x.", "..."),
    ]


def test_render_shows_the_mark_in_the_air():
    assert GAME.render(("X..", ".o.", "...")) == "X..\n.o.\n..."


def test_against_random_is_uniform_over_the_random_players_moves():
    game = AgainstRandom(TIC_TAC_TOE, "X")
    assert isinstance(game, StochasticGame)
    assert game.initial == TIC_TAC_TOE.initial and game.players == ("X", "O")
    assert game.to_move(game.initial) == CHANCE
    assert game.actions(game.initial) == TIC_TAC_TOE.actions(TIC_TAC_TOE.initial)
    assert all(
        game.probability(game.initial, a) == pytest.approx(1 / 9)
        for a in game.actions(game.initial)
    )
    after = game.result(game.initial, (1, 1))
    assert after == ("...", ".X.", "...")
    assert game.to_move(after) == "O"
    with pytest.raises(ValueError, match="chance"):
        game.probability(after, (0, 0))
    with pytest.raises(ValueError, match="outcome"):
        game.probability(game.initial, (5, 5))
    assert (
        game.is_terminal(("XXX", "OO.", "...")) and game.utility(("XXX", "OO.", "..."), "O") == -1
    )
    assert game.lines == TIC_TAC_TOE.lines
    assert repr(game) == "AgainstRandom(KInARow(3, 3, 3), 'X')"


def test_against_random_needs_a_player_of_the_game():
    with pytest.raises(ValueError, match="player"):
        AgainstRandom(TIC_TAC_TOE, "Z")


def test_against_random_terminal_states_are_not_chance_nodes():
    game = AgainstRandom(TIC_TAC_TOE, "X")
    over = ("OOO", "XX.", "X..")  # O has won; by the counts it would be X's turn
    assert game.is_terminal(over)
    assert game.to_move(over) != CHANCE
    assert game.to_move(over) == TIC_TAC_TOE.to_move(over)
