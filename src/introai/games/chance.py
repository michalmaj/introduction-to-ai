"""Games with chance: slippery tic-tac-toe and a random opponent as chance (lesson 3.7).

In slippery tic-tac-toe a move does not always land where it was aimed. A move
first gives a chance state, "the mark is in the air": the same board with the
aimed mark in lower case, for example ``("X..", ".o.", "...")`` when O aims at
the centre. Chance then decides where the mark lands:

- with probability 1 − *p* on the aimed cell;
- with probability *p* on another free cell, each one equally likely;
- on the aimed cell with probability 1 when no other cell is free.

``AgainstRandom`` turns an ordinary game into a game with chance by treating
the moves of a player who plays at random as chance outcomes.
"""

from __future__ import annotations

from typing import Any

from introai.games.core import CHANCE, Action, Game, Player, State, StochasticGame
from introai.games.kinarow import EMPTY, Board, Cell, KInARow
from introai.trace import emit


class SlipperyKInARow(KInARow, StochasticGame):
    """``k`` in a row where a mark slips to another free cell with probability ``p``."""

    def __init__(self, m: int = 3, n: int = 3, k: int = 3, p: float = 0.2) -> None:
        if not 0 <= p <= 1:
            raise ValueError(f"the slip probability lies between 0 and 1: got {p}")
        super().__init__(m, n, k)
        self.p = p

    def __repr__(self) -> str:
        return f"SlipperyKInARow({self.m}, {self.n}, {self.k}, p={self.p})"

    def aim(self, state: Board) -> tuple[Cell, str] | None:
        """The cell and the (upper-case) mark in the air, or ``None`` at a decision state."""
        for r, row in enumerate(state):
            for c, mark in enumerate(row):
                if mark in "xo":
                    return (r, c), mark.upper()
        return None

    def to_move(self, state: Board) -> str:
        return CHANCE if self.aim(state) else super().to_move(state)

    def outcomes(self, state: Board) -> dict[Cell, float]:
        """Where the mark in the air may land, with probabilities, row by row.

        Outcomes with probability 0 (every slip when ``p`` = 0, the aimed cell
        when ``p`` = 1 and another cell is free) are left out.
        """
        aim = self.aim(state)
        if aim is None:
            raise ValueError(f"{state!r} is not a chance state: no mark is in the air")
        aimed, _ = aim
        cells = [
            (r, c)
            for r, row in enumerate(state)
            for c, mark in enumerate(row)
            if mark == EMPTY or (r, c) == aimed
        ]
        if len(cells) == 1:
            return {aimed: 1.0}
        slip = self.p / (len(cells) - 1)
        chances = {cell: (1 - self.p if cell == aimed else slip) for cell in cells}
        return {cell: chance for cell, chance in chances.items() if chance > 0}

    def actions(self, state: Board) -> list[Cell]:
        """The empty cells at a decision state; the landing cells at a chance state."""
        if self.aim(state) is None:
            return super().actions(state)
        return list(self.outcomes(state))

    def probability(self, state: Board, outcome: Cell) -> float:
        chances = self.outcomes(state)
        if outcome not in chances:
            raise ValueError(f"{outcome!r} is not an outcome of {state!r}")
        return chances[outcome]

    def result(self, state: Board, action: Cell) -> Board:
        """A decision state gets the aimed mark in lower case; a chance state lands it."""
        emit("result", state=state, action=action)
        aim = self.aim(state)
        if aim is None:
            try:
                r, c = action
                valid = 0 <= r < self.m and 0 <= c < self.n and state[r][c] == EMPTY
            except (TypeError, ValueError):
                valid = False
            if not valid:
                raise ValueError(f"{action!r} is not an empty cell (row, col) of this board")
            return _put(state, action, super().to_move(state).lower())
        if action not in self.outcomes(state):
            raise ValueError(f"{action!r} is not a cell the mark in the air can land on")
        aimed, mark = aim
        return _put(_put(state, aimed, EMPTY), action, mark)

    def is_terminal(self, state: Board) -> bool:
        """A chance state is never terminal: the mark in the air has not landed yet."""
        return self.aim(state) is None and super().is_terminal(state)


def _put(state: Board, cell: Cell, mark: str) -> Board:
    r, c = cell
    row = state[r]
    return state[:r] + (row[:c] + mark + row[c + 1 :],) + state[r + 1 :]


SLIPPERY_TIC_TAC_TOE = SlipperyKInARow(3, 3, 3, 0.2)
"""The lesson's game: tic-tac-toe where a mark slips with probability 0.2."""


class AgainstRandom(StochasticGame):
    """``game`` seen by a player whose opponent ``random_player`` picks moves uniformly at random.

    The turns of ``random_player`` become chance nodes: every legal move is an
    outcome with probability 1 / (number of moves). The states, the moves and
    everything else are those of ``game``.
    """

    def __init__(self, game: Game, random_player: Player) -> None:
        if random_player not in game.players:
            raise ValueError(f"{random_player!r} is not a player of {game!r}: {game.players}")
        self.game = game
        self.random_player = random_player
        self.initial = game.initial
        self.players = game.players

    def __repr__(self) -> str:
        return f"AgainstRandom({self.game!r}, {self.random_player!r})"

    def __getattr__(self, name: str) -> Any:
        if name == "game":
            raise AttributeError(name)
        return getattr(self.game, name)

    def to_move(self, state: State) -> Player:
        """The wrapped game's player, or ``CHANCE`` where the random player would move.

        A terminal state is never a chance node, even if by the rules it would be the
        random player's turn.
        """
        mover = self.game.to_move(state)
        if mover == self.random_player and not self.game.is_terminal(state):
            return CHANCE
        return mover

    def actions(self, state: State) -> list[Action]:
        return list(self.game.actions(state))

    def result(self, state: State, action: Action) -> State:
        return self.game.result(state, action)

    def is_terminal(self, state: State) -> bool:
        return self.game.is_terminal(state)

    def utility(self, state: State, player: Player) -> float:
        return self.game.utility(state, player)

    def probability(self, state: State, outcome: Action) -> float:
        if self.to_move(state) != CHANCE:
            raise ValueError(f"{state!r} is not a chance node: {self.to_move(state)} chooses here")
        moves = self.actions(state)
        if outcome not in moves:
            raise ValueError(f"{outcome!r} is not an outcome of {state!r}")
        return 1 / len(moves)
