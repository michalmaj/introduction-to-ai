**English** | [Polski](answers.pl.md)

# Lesson 3.7 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/03_games_and_csp/07_expectimax/README.md).

## Part A

The answer:

```python
EXPECTIMINIMAX_VALUES = {
    "A": 4.2,
    "B": 3.5,
    "C": 4.2,
    "D": 3.8,
    "E": 3,
    "F": 4,
    "G": 1,
    "H": 5,
    "I": 2,
    "J": 8,
}
BEST_MOVE = "C"
SQUARED_BEST_MOVE = "B"
```

**Tree 1.** The MIN nodes take the smaller leaf: E = min(3, 8) = 3, F = min(6, 4) = 4, G = min(9, 1) = 1, H = min(5, 7) = 5, I = min(2, 6) = 2, J = min(8, 9) = 8. The chance nodes compute the expected value:

- B = 0.5 · 3 + 0.5 · 4 = 3.5;
- C = 0.2 · 1 + 0.8 · 5 = 4.2;
- D = 0.7 · 2 + 0.3 · 8 = 3.8.

MAX picks C, and the root is worth 4.2:

<!-- generated:game-tree example=expectimax_exercise values=expectiminimax -->
```mermaid
graph TD
    A["▲ A = 4.2"] --> B(("B = 3.5"))
    A ==> C(("C = 4.2"))
    A --> D(("D = 3.8"))
    B -->|0.5| E["▼ E = 3"]
    B -->|0.5| F["▼ F = 4"]
    C -->|0.2| G["▼ G = 1"]
    C -->|0.8| H["▼ H = 5"]
    D -->|0.7| I["▼ I = 2"]
    D -->|0.3| J["▼ J = 8"]
    E --> E1(["E1: 3"])
    E --> E2(["E2: 8"])
    F --> F1(["F1: 6"])
    F --> F2(["F2: 4"])
    G --> G1(["G1: 9"])
    G ==> G2(["G2: 1"])
    H ==> H1(["H1: 5"])
    H --> H2(["H2: 7"])
    I --> I1(["I1: 2"])
    I --> I2(["I2: 6"])
    J --> J1(["J1: 8"])
    J --> J2(["J2: 9"])
```
<!-- /generated -->

The tree is chosen so that each typical mistake gives a different move. Treating chance as an opponent gives B = 3, C = 1 and D = 2, so it picks B. A plain average gives B = 3.5, C = 3 and D = 5, so it picks D.

**Tree 2.** As given, B = 0.5 · 2 + 0.5 · 8 = 5 and C = 0.5 · 5 + 0.5 · 6 = 5.5, so MAX picks C:

<!-- generated:game-tree example=scale_exercise values=expectiminimax -->
```mermaid
graph TD
    A["▲ A = 5.5"] --> B(("B = 5"))
    A ==> C(("C = 5.5"))
    B -->|0.5| B1(["B1: 2"])
    B -->|0.5| B2(["B2: 8"])
    C -->|0.5| C1(["C1: 5"])
    C -->|0.5| C2(["C2: 6"])
```
<!-- /generated -->

With the leaves squared, B = 0.5 · 4 + 0.5 · 64 = 34 and C = 0.5 · 25 + 0.5 · 36 = 30.5, so MAX picks B:

<!-- generated:game-tree example=scale_exercise values=expectiminimax transform=square -->
```mermaid
graph TD
    A["▲ A = 34"] ==> B(("B = 34"))
    A --> C(("C = 30.5"))
    B -->|0.5| B1(["B1: 4"])
    B -->|0.5| B2(["B2: 64"])
    C -->|0.5| C1(["C1: 25"])
    C -->|0.5| C2(["C2: 36"])
```
<!-- /generated -->

Had the chance nodes been MIN nodes, the choice would not change: before the change B = 2 and C = 5, after it B = 4 and C = 25, so C both times.

## Part B

The reference solution is the minimax of lesson 3.1 with a fourth case for a chance node and a dictionary `solved` made at the start of every call. Every state is solved once: for the whole slippery game that is 21,645 states and 81,918 calls of `result`.

Alternatives:

- [three_functions.py](alternatives/three_functions.py) has three functions, as in the textbook: for MAX, MIN and chance nodes. The function that picks which one to call uses a single transposition table.
- [chance_before_terminal.py](alternatives/chance_before_terminal.py) checks the `CHANCE` case before the terminal test. The order does not matter, because a chance node is never a terminal state.
- [functools_cache.py](alternatives/functools_cache.py) uses `functools.cache` on an inner function instead of its own dictionary. The inner function is made in every call, so its memory is new too.

## Review questions

### 1. Why the centre

In ordinary tic-tac-toe every opening leads to a draw with good play, so minimax sees nine moves worth 0. With slipping the game stops being a forced draw. The opponent may fail to block a threat because their mark slips, and my own mark may slip onto a cell that is useful anyway. The centre lies on four lines, a corner on three, and an edge cell on two. A cross in the centre therefore gives the most chances to profit from the other side's slips. With *p* = 0.2 the centre is worth 0.3347, a corner 0.1654 and an edge cell 0.0974.

A good answer includes:

- why minimax cannot tell the openings apart: with good play they all end in a draw;
- the role of slipping: failed blocks, and threats of the opponent that do not come true;
- the number of lines through the centre, a corner and an edge cell.

### 2. Squared leaves

Minimax only compares values with each other. Squaring positive numbers does not change their order, so minimax picks the same move. Expectimax computes weighted averages, and in an average distances count too. Squaring lifts large values a lot: in B the leaf 8 becomes 64 and pulls the average up, so the risky B (2 or 8) overtakes the safer C (5 or 6). Expectimax's decisions are certain to stay the same only under *a*·*x* + *b* with *a* > 0. That is why an evaluation function in a game with chance must be proportional to the expected value, not merely keep the order.

A good answer includes:

- the difference between comparing values and averaging them;
- the numbers of tree 2 (5 and 5.5 before the change, 34 and 30.5 after it);
- the conclusion about the scale of an evaluation function.

### 3. Expectimax against a random opponent

Expectimax assumes that X plays at random, so it picks the moves with the highest average win. Some of them leave X a win that a good player would find and a random one hits only sometimes. That is why expectimax wins more often (937 times), but in a few games the random X happens to hit such a move (6 losses). Minimax assumes that X plays as well as possible, so it never takes a risk: it does not lose, but in 178 games it settles for a draw it did not have to accept.

A good answer includes:

- each method's assumption about the opponent;
- an explanation of the losses: moves that are good on average but leave a gap a random player sometimes hits;
- a remark that the gain depends on how accurate the model of the opponent is.

### 4. The transposition table

Many paths lead to the same board: different move orders and different outcomes of slipping. The tree of the whole game has on the order of (9!)² leaves, but there are only 21,645 distinct states. The table makes sure each state is solved once, so the cost depends on the number of states, not on the number of paths to them. The values in the table are computed for one player, the one to move at the start, and for one game, with one *p*. A table left over from a previous call would give values from another game or for the opponent, that is with the opposite sign.

A good answer includes:

- positions that repeat as the source of the saving;
- the number of states of the whole game, or a comparison with the size of the tree;
- the two reasons why old values would be wrong: another game and another player.

### 5. Slipping only to a neighbouring cell

Only the game changes: the list of outcomes at a chance node (the chosen cell and the free neighbouring cells) and their probabilities. You also have to decide what happens when no neighbour is free. The simplest choice is that the mark then lands on the chosen cell. `expectiminimax_search` does not change at all, because it uses only `actions`, `result` and `probability`.

A good answer includes:

- the changes to `actions` and `probability` at chance nodes;
- the case with no free neighbour;
- the statement that the search stays the same, because it knows the game only through its interface.
