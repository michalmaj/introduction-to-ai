**English** | [Polski](README.pl.md)

# Lesson 3.7 — Expectimax: games with chance

**Optional** · Prerequisites: 3.3 Evaluation functions and depth limits (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- add chance nodes to a game tree and compute their expected value by hand;
- implement expectiminimax with a transposition table and solve the whole game of slippery tic-tac-toe with it;
- explain why in a game with chance the scale of the values matters, not only their order;
- treat a random opponent as a chance node and judge what you gain by it and what you risk.

## The problem

The minimax of lesson 3.1 assumes that a move has a certain outcome: whoever puts a cross in a corner has a cross in that corner. In many games this is not so. In backgammon dice decide the move, in bridge the deal of the cards, and a warehouse robot that grabs a parcel sometimes drops it. A player still chooses a move, but what comes of it depends partly on chance.

In this lesson the game with chance is **slippery tic-tac-toe**. A player aims at a cell, but with probability *p* the mark slips to another free cell, drawn from the remaining ones. With *p* = 0 it is ordinary tic-tac-toe: with good play on both sides it ends in a draw, and all nine openings are equally good. What is the game worth with *p* = 0.2, and which cell should you open with?

## Intuition

The opponent in minimax always picks the reply that is worst for us. Chance does not work like that: it does not want to harm us or help us, it just draws. Assuming the worst outcome of the draw would be too cautious. It makes more sense to compute what a move gives on average, counting every possible outcome with a weight equal to its probability. That is the expected value you know from statistics.

So the game tree gets a third kind of node. Besides the MAX and MIN nodes there are **chance nodes**. Nobody chooses a move there: chance decides what happens next.

## Formal model and pseudocode

### Chance nodes

A game with chance has the same parts as the game of lesson 3.1. At a chance node they work like this:

- `to_move(s)` returns the constant `CHANCE` from `introai.games`;
- `actions(s)` lists the possible outcomes *r* of the draw, for example the cells the mark may land on;
- `result(s, r)` is the state after outcome *r*;
- the new method `probability(s, r)` gives the probability P(*r*). The probabilities of the outcomes of one node sum to 1.

A chance node is never a terminal state, because chance has yet to decide what happens.

### The expectiminimax value

The value of a state from MAX's point of view is:

$$
\text{EXPECTIMINIMAX}(s) =
\begin{cases}
\text{UTILITY}(s, \text{MAX}) & \text{if } s \text{ is a terminal state,} \\
\max_{a} \text{EXPECTIMINIMAX}(\text{RESULT}(s, a)) & \text{if MAX is to move,} \\
\min_{a} \text{EXPECTIMINIMAX}(\text{RESULT}(s, a)) & \text{if MIN is to move,} \\
\sum_{r} P(r) \cdot \text{EXPECTIMINIMAX}(\text{RESULT}(s, r)) & \text{if chance decides.}
\end{cases}
$$

The first three cases are the minimax of lesson 3.1. The fourth is new: a chance node is worth the sum of the values of its outcomes, each multiplied by its probability. Russell and Norvig call this value expectiminimax. In games without an opponent, where only MAX nodes and chance nodes are left, people speak of expectimax. In practice the two names are used interchangeably, and the lesson's title uses the shorter one.

### Pseudocode

As in lesson 3.1, the value is computed for the player to move in the starting state:

```text
EXPECTIMINIMAX-SEARCH(game, state):
    player ← game.to_move(state)
    return VALUE(state)

VALUE(s):
    if game.is_terminal(s): return (game.utility(s, player), no move)
    if game.to_move(s) = CHANCE:
        v ← the sum over r in game.actions(s) of game.probability(s, r) · the value of VALUE(game.result(s, r))
        return (v, no move)
    for every move a in game.actions(s) compute the value of VALUE(game.result(s, a))
    if game.to_move(s) = player: return the largest of these values and its move
    otherwise: return the smallest of them and its move
```

The starting state is always a state where a player chooses. At a chance node there is no move to choose.

### Slippery tic-tac-toe

The game `SLIPPERY_TIC_TAC_TOE` from `introai.games` is slippery tic-tac-toe with *p* = 0.2. The class `SlipperyKInARow` lets you set another *p*. One move takes two steps:

1. **The player aims.** They choose a free cell, as in the ordinary game. This gives a chance state, "the mark in the air": the same board with the aimed mark written in lower case. When O aims at the centre of the board `X.. / ... / ...`, the state is `("X..", ".o.", "...")`.
2. **Chance decides where the mark lands.** With probability 1 − *p* the mark hits the chosen cell, and with probability *p* it slips to one of the other free cells, each equally likely. When the chosen cell is the only free one left, the mark lands there for sure.

An example: X is to move in the position `X.. / .O. / ...` and aims at the bottom right corner. Seven cells are free, so the mark hits the corner with probability 0.8 and each of the other six cells with probability 0.2 / 6 ≈ 0.033:

```python
from introai.games import SLIPPERY_TIC_TAC_TOE as game

air = game.result(("X..", ".O.", "..."), (2, 2))  # ("X..", ".O.", "..x")
game.to_move(air)  # "CHANCE"
game.probability(air, (2, 2))  # 0.8
game.probability(air, (0, 1))  # 0.0333...
game.result(air, (0, 1))  # ("XX.", ".O.", "...")
```

A move is still a `(row, col)` pair, and an outcome of the draw is the cell where the mark landed.

### Cost and the transposition table

Chance multiplies the tree. After every move of a player comes a chance node where the mark may land on any free cell. With *k* free cells a player has *k* moves, and each of them gives up to *k* outcomes. So the tree has on the order of (*k*!)² leaves, not *k*! as in the ordinary game. Take the position `.X. / .O. / .X.`, with O to move and six free cells. Minimax calls `result` 1,108 times there, and expectiminimax in the slippery game 934,962 times. From the empty board such a search would not finish in reasonable time.

What helps is the same as in lesson 3.1: **positions repeat**. Many move orders give the same board, and in this game so do different outcomes of the draw. A transposition table, a dictionary with the values of positions already solved, makes sure each position is solved once. With it the same position costs 1,798 calls of `result`. The whole game from the empty board has 21,645 distinct states, decision and chance ones, and the search with a table calls `result` 81,918 times and finishes in a fraction of a second.

The table must be made anew in every call of the search. The values stored in it belong to one game, with one *p*, and to one player: the one to move in the starting state. A dictionary shared by many calls gives a new search values from another game or computed for the opponent.

### The scale of values matters

Minimax only compares values with each other: it checks which is larger. If we change the leaf values so that their order stays the same, for example by taking the square root of every positive value, minimax chooses the same moves.

Expectimax computes averages, and in an average the distances between values count too. Take two chance nodes P and Q, each with two outcomes of probability 1/2:

| Node | Outcomes | Expected value | Outcomes after the square root | Expected value |
|---|---|---|---|---|
| P | 1 and 9 | 5 | 1 and 3 | 2 |
| Q | 4 and 5 | 4.5 | 2 and ≈ 2.24 | ≈ 2.12 |

Before the square root MAX chooses P, and after it Q, although the order of the outcomes did not change. Only a linear, increasing change guarantees that expectimax chooses the same moves: replacing every value *x* by *a*·*x* + *b* with *a* > 0.

This matters for lesson 3.3. In a game with chance an evaluation function cannot merely rank positions from worse to better. It must be proportional to the expected value of the position, for example to the chance of winning. An evaluation squeezed by *x* / (1 + |*x*|) keeps the order and works well in minimax, but it changes the proportions, so in expectimax it can lead to other moves.

### A random opponent is a chance node too

An opponent who plays at random can also be a chance node. `AgainstRandom(TIC_TAC_TOE, "X")` from `introai.games` is ordinary tic-tac-toe seen through the eyes of O, who knows that X picks moves blindly, each with the same probability. X's moves then become outcomes of a draw.

Minimax plays everyone as if facing the best possible opponent. Against a random X it never loses, but it wins less often than it could. Expectimax assumes a random opponent and readily plays moves that give a good chance of winning even though a good opponent would punish them. In 1,000 games as O against a random X (seeds 0–999) expectimax won 937 times, drew 57 and lost 6, while minimax won 822 times and drew 178. The gain is worth as much as the assumption about the opponent. Against someone who plays well, the risky moves of expectimax can lose.

### Limitations

- **Pruning hardly works.** Alpha-beta cuts off a branch when it knows its value cannot cross a bound. The value of a chance node depends on all its outcomes, so until each has been examined nothing certain is known about it. Pruning is possible only when bounds on the utility are known, for example −1 to 1. Ballard described such a variant of alpha-beta and called it \*-minimax.
- **The probabilities must be known.** Expectimax is only as good as its model of chance. If the real *p* is 0.3 and the search assumes 0.1, the best moves may be different.
- **The cost grows with the number of outcomes.** A roll of two dice in backgammon has 21 distinct outcomes, so the tree grows much faster than in tic-tac-toe. In such games the search is shallow, and positions at the cutoff are scored by an evaluation function, as in lesson 3.3.

## Trace it by hand

### Worked example

MAX chooses between two chance nodes, drawn as circles. At each of them chance decides which MIN node the game reaches, and MIN then picks one of two leaves. The numbers on the edges leaving the chance nodes are probabilities, and the leaf values are from MAX's point of view:

<!-- generated:game-tree example=worked_chance_tree -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    B -->|0.5| D["▼ D"]
    B -->|0.5| E["▼ E"]
    C -->|0.25| F["▼ F"]
    C -->|0.75| G["▼ G"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F --> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G --> G2(["G2: 4"])
```
<!-- /generated -->

We work from the leaves up to the root:

1. **MIN nodes** take the smallest value: D = min(2, 4) = 2, E = min(7, 3) = 3, F = min(1, 6) = 1, G = min(5, 4) = 4.
2. **Chance nodes** take the expected value: B = 0.5 · 2 + 0.5 · 3 = 2.5, and C = 0.25 · 1 + 0.75 · 4 = 3.25.
3. **MAX** picks the larger: A = max(2.5, 3.25) = 3.25, so the move to C.

<!-- generated:game-tree example=worked_chance_tree values=expectiminimax -->
```mermaid
graph TD
    A["▲ A = 3.25"] --> B(("B = 2.5"))
    A ==> C(("C = 3.25"))
    B -->|0.5| D["▼ D = 2"]
    B -->|0.5| E["▼ E = 3"]
    C -->|0.25| F["▼ F = 1"]
    C -->|0.75| G["▼ G = 4"]
    D --> D1(["D1: 2"])
    D --> D2(["D2: 4"])
    E --> E1(["E1: 7"])
    E --> E2(["E2: 3"])
    F ==> F1(["F1: 1"])
    F --> F2(["F2: 6"])
    G --> G1(["G1: 5"])
    G ==> G2(["G2: 4"])
```
<!-- /generated -->

The thick edges are the players' choices that best play can reach. Below a chance node every edge is thin, because chance chooses nothing.

If chance were treated as an opponent, a chance node would get its worst outcome: B = min(2, 3) = 2 and C = min(1, 4) = 1. MAX would then pick B, because in the worst case it gets more there. Expectimax picks C: a worse outcome can happen there, but only with probability 0.25, and in the other cases MAX gets 4.

### Your turn

**Tree 1.** Compute the expectiminimax values of all inner nodes: first the MIN nodes E to J, then the chance nodes B, C and D, and finally the root A.

<!-- generated:game-tree example=expectimax_exercise -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    A --> D(("D"))
    B -->|0.5| E["▼ E"]
    B -->|0.5| F["▼ F"]
    C -->|0.2| G["▼ G"]
    C -->|0.8| H["▼ H"]
    D -->|0.7| I["▼ I"]
    D -->|0.3| J["▼ J"]
    E --> E1(["E1: 3"])
    E --> E2(["E2: 8"])
    F --> F1(["F1: 6"])
    F --> F2(["F2: 4"])
    G --> G1(["G1: 9"])
    G --> G2(["G2: 1"])
    H --> H1(["H1: 5"])
    H --> H2(["H2: 7"])
    I --> I1(["I1: 2"])
    I --> I2(["I2: 6"])
    J --> J1(["J1: 8"])
    J --> J2(["J2: 9"])
```
<!-- /generated -->

Write them into the dictionary `EXPECTIMINIMAX_VALUES` in Part A of `task.py`, and MAX's move at the root into `BEST_MOVE`.

**Tree 2.** Work out which move MAX chooses in this tree:

<!-- generated:game-tree example=scale_exercise -->
```mermaid
graph TD
    A["▲ A"] --> B(("B"))
    A --> C(("C"))
    B -->|0.5| B1(["B1: 2"])
    B -->|0.5| B2(["B2: 8"])
    C -->|0.5| C1(["C1: 5"])
    C -->|0.5| C2(["C2: 6"])
```
<!-- /generated -->

Then square every leaf (2 becomes 4, 8 becomes 64, and so on) and compute again. Write MAX's move in the squared tree into `SQUARED_BEST_MOVE`. Review question 2 comes back to what you see here.

## Properties

| | Expectiminimax |
|---|---|
| Time | O(*b*<sup>*m*</sup> *n*<sup>*m*</sup>) without a transposition table, where *b* is the number of moves, *n* the number of outcomes of a draw and *m* the number of moves to the end of the game; with a table it grows with the number of distinct states |
| Memory | O(*m*) without a table; with a table it grows with the number of distinct states |
| Optimality | picks the move with the largest expected value, provided the model of chance is true |
| Pruning | none in general |

Slippery tic-tac-toe with *p* = 0.2 is worth 0.3347 to X: chance gives an edge to whoever starts. The best opening is the centre (0.3347), a corner is worth 0.1654, and an edge cell 0.0974. In ordinary tic-tac-toe minimax cannot tell these openings apart, because all of them are worth 0. In the notebook you will see how these values change with *p*.

## Common mistakes

1. **Chance as an opponent.** A chance node gets the smallest value of its outcomes, as if the opponent moved there. This happens in code like `max if mover == player else min` without a separate `CHANCE` case. The search then plays too cautiously and avoids the moves that give the most on average.
2. **A plain average.** A chance node takes the arithmetic mean of its outcomes and ignores `game.probability`. In the slippery game hitting the chosen cell has probability 0.8 and each slip much less, so such an average greatly overrates the slips.
3. **The turn flips at a chance node.** The search passes a "maximizing" flag down and flips it at every level of the tree, the chance level included. The search then lets the player who aimed choose again after the draw. Who is to move is decided by `game.to_move(s)`, not by the parity of the depth.
4. **No transposition table.** The search is correct and passes the tests on small positions, but it cannot solve the whole game in time. The test `test_whole_game` stops it after 200,000 calls of `result`.
5. **A table shared between calls.** The dictionary lives outside the function, at module level or as a default argument value, and survives the call. The next search, with another *p* or for the other player, gets old, wrong values from it.
6. **A chance node at the start.** The search is given a state where the mark is still in the air. Nobody chooses a move there, so there is nothing to return. The value of an opening, that is of the state after aiming, is the expected value of the outcomes: the sum of P(*r*) times the value of the state after outcome *r*. Once the mark has landed the opponent is to move, so the value the search returns for them must be taken with the opposite sign.

The lesson's tests catch the first five mistakes. The sixth is about how you use the search, and it comes back in the notebook.

## Task

### Part A: expectiminimax by hand

Fill in the dictionary `EXPECTIMINIMAX_VALUES` and the constants `BEST_MOVE` and `SQUARED_BEST_MOVE` in `task.py` for the trees of the "Your turn" section. Values may be decimals. The test accepts them to within 0.005.

### Part B: implementation

Implement in `task.py` the function `expectiminimax_search(game, state)`, which:

- uses only `game.to_move`, `game.actions`, `game.result`, `game.is_terminal`, `game.utility` and `game.probability`;
- returns a pair `(value, move)`: the expected value of `state` for the player to move there and the move that gives that value; when the game is already over, the move is `None`;
- is always given a state where a player chooses, never a chance node;
- works on trees with chance nodes, in slippery tic-tac-toe and in ordinary tic-tac-toe against a random opponent;
- has a transposition table, made anew in every call.

The values are sums of products of floating-point numbers, so the tests compare them to within 10<sup>−9</sup>. They also accept any move whose value is that close to the best one.

`task.py` does not import `introai.games.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/03_games_and_csp/07_expectimax
```

The failure messages say which property is broken. If only `test_whole_game` fails, the search computes the right values but lacks a transposition table.

### Acceptance criteria

- All of the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **The choice between equal moves.** Every move with the best value is good, so the tests do not check which of the equal ones you pick.
- **A chance node at the start.** The tests never give a state with the mark in the air.
- **Running time.** The whole-game test counts calls of `result`, not seconds. Slow but frugal code passes.
- **Understanding.** Passing tests do not prove that you can explain why expectimax picks the centre.
- **Workarounds of the import ban.** The test detects a plain import of `introai.games.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. How do the values of the centre, corner and edge openings change with *p* from 0 to 1?
2. In how many positions does slipping change the best move with *p* = 0.1, 0.2 and 0.3?
3. O against a random X: out of 1,000 games, how many does expectimax win, draw and lose, and how many does minimax?

## Review questions

1. In ordinary tic-tac-toe minimax considers all nine openings equally good. Why does expectimax pick the centre with *p* = 0.2?
2. Compare expectimax's moves in tree 2 of Part A before and after squaring the leaves. What would happen to minimax's move? Explain the difference.
3. Playing O against a random X, expectimax won 937 games out of 1,000 and lost 6, while minimax won 822 and lost none. Why does expectimax win more often and still lose sometimes?
4. Why does a transposition table make the whole slippery game feasible, and why must it be made anew in every call?
5. Suppose a mark can slip only to a neighbouring cell. What has to change in the game, and what in your `expectiminimax_search`?

## If you get stuck

<details>
<summary>Hint 1: where to start</summary>

Take your `minimax_search` from lesson 3.1. It already has the cases of a terminal state, the player's move and the opponent's move. Add a fourth: when `game.to_move(s) == CHANCE`, sum `game.probability(s, r) * value(game.result(s, r))` over all `r` in `game.actions(s)` and return the sum with no move.

</details>

<details>
<summary>Hint 2: the values come out wrong</summary>

The player the values are computed for is `player = game.to_move(state)` from the starting state, and it does not change during the search. At every node check `game.to_move(s)`: if it is `player`, take the largest value; if `CHANCE`, the expected value; otherwise the smallest. Do not switch players by depth.

</details>

<details>
<summary>Hint 3: only the whole-game test fails</summary>

Add a dictionary `solved = {}` inside `expectiminimax_search`, before the helper function. At the start of the helper check whether the state is already in the dictionary, and before every `return` store the result there. The key is the state, because within one call `player` does not change. The alternative solution of lesson 3.1 with a transposition table shows the pattern.

</details>

## Key takeaways

- A chance node is worth the sum of the values of its outcomes weighted by their probabilities. Chance is not an opponent.
- Expectiminimax is minimax with one more case. Who is to move is always decided by `to_move`.
- Chance multiplies the tree, and a transposition table, made anew in every call, brings the cost down to the number of distinct positions.
- In expectimax the scale of values matters, not only their order. An evaluation function must be proportional to the expected value.
- The model of chance, including the model of the opponent, decides the moves. A good model pays off, a wrong one exposes you to losses.

## What next

- After your own attempt, compare with the solution and answers in [solutions/03_games_and_csp/07_expectimax/](../../../solutions/03_games_and_csp/07_expectimax/).
- Lesson 3.8 shows another way to handle large games: instead of searching the whole tree, it plays many random games and estimates the values of moves from them. Probability comes back in module 6, and the expected value of decisions in [module 8](../../08_reinforcement_learning/README.md), on reinforcement learning.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 5.5 (stochastic games).
- B. W. Ballard, *The \*-minimax search procedure for trees containing chance nodes*, Artificial Intelligence 21(3), 1983, pp. 327–350.
