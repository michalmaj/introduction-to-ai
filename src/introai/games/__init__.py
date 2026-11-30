"""Games: the game interface, tic-tac-toe and its relatives, games with chance, small trees."""

from introai.games.chance import SLIPPERY_TIC_TAC_TOE, AgainstRandom, SlipperyKInARow
from introai.games.core import CHANCE, Action, Game, Player, State, StochasticGame
from introai.games.kinarow import TIC_TAC_TOE, KInARow
from introai.games.trees import ChanceTree, GameTree

__all__ = [
    "CHANCE",
    "SLIPPERY_TIC_TAC_TOE",
    "TIC_TAC_TOE",
    "Action",
    "AgainstRandom",
    "ChanceTree",
    "Game",
    "GameTree",
    "KInARow",
    "Player",
    "SlipperyKInARow",
    "State",
    "StochasticGame",
]
