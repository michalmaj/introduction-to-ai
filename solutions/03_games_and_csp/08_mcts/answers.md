**English** | [Polski](answers.pl.md)

# Lesson 3.8 — answers

Look here only after your own attempt. The tasks are in the [lesson](../../../modules/03_games_and_csp/08_mcts/README.md).

## Part A

The answer:

```python
UCB_AT_ROOT = {"B": 1.58, "C": 1.45, "D": 1.69}
SELECTED_PATH = ["A", "D", "I"]
STATS_AFTER = {
    "B": (6, 8),
    "C": (2, 5),
    "D": (2, 4),
    "I": (1, 2),
    "J": (0, 1),
    "S": (1, 1),
}
```

**UCB1 at the root.** N(A) = 16, so ln 16 ≈ 2.773:

- UCB1(B) = 6/8 + √2 · √(2.773 / 8) ≈ 0.750 + 0.833 = 1.583;
- UCB1(C) = 2/5 + √2 · √(2.773 / 5) ≈ 0.400 + 1.053 = 1.453;
- UCB1(D) = 1/3 + √2 · √(2.773 / 3) ≈ 0.333 + 1.360 = 1.693.

B has the best average, but D was visited least and gets the largest exploration bonus, so selection goes to D.

**On at D.** N(D) = 3, and ln 3 ≈ 1.099. UCB1(I) = 1/1 + √2 · √(1.099 / 1) ≈ 1 + 1.482 = 2.482, and UCB1(J) = 0/1 + 1.482 = 1.482. Selection goes to I. The node I has the untried moves S and T, so selection stops at I:

<!-- generated:mcts-tree example=mcts_exercise show=ucb -->
```mermaid
graph TD
    A["▲ A 16"] -->|1.58| B["▼ B 6/8"]
    A -->|1.45| C["▼ C 2/5"]
    A ==>|1.69| D["▼ D 1/3"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D ==>|2.48| I["▲ I 1/1"]
    D -->|1.48| J["▲ J 0/1"]
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,S,T,U,V untried
```
<!-- /generated -->

**The rest of the iteration.** Expansion adds S, the first untried move of I. S is a terminal state where MAX wins, so the simulation ends at once. Back-propagation:

- S: the move to S was chosen by the player at I, MAX, who won, so S has 1/1;
- I: the move to I was chosen by the player at D, MIN, who lost, so I gets 0 and has 1/2;
- D: the move to D was chosen by MAX, so D gets 1 and has 2/4;
- A has 17 visits, and B, C and J do not change.

<!-- generated:mcts-tree example=mcts_exercise show=after -->
```mermaid
graph TD
    A["▲ A 17"] --> B["▼ B 6/8"]
    A --> C["▼ C 2/5"]
    A --> D["▼ D 2/4"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D --> I["▲ I 1/2"]
    D --> J["▲ J 0/1"]
    I --> S(["S 1/1"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,T,U,V untried
    classDef changed stroke-width:3px,font-weight:bold
    class A,D,I,S changed
```
<!-- /generated -->

The most common slip is to add 1 to I as well. That is exactly the mistake "every reward for the root player": the statistics of I belong to MIN.

## Part B

The reference solution is six short functions that match the lesson's pseudocode. `mcts_search` makes `random.Random(seed)` once and passes it to `simulate`. Expansion takes the first untried move, and the final move leads to the root's most visited child.

Alternatives:

- [best_average_move.py](alternatives/best_average_move.py) picks the root's child with the best average at the end instead of the most visited one. After many iterations the two choices almost always agree, because UCB1 visits the best child most.
- [random_expansion.py](alternatives/random_expansion.py) expands a random untried move, drawn with the same `rng`, so the search can still be repeated.
- [children_first.py](alternatives/children_first.py) puts the new child at the front of the `children` list. The order of the children does not matter, except for breaking ties in UCB1.
- [recursive_iteration.py](alternatives/recursive_iteration.py) writes one iteration as a recursive descent that returns the playout's terminal state and updates the statistics on the way back.

## Review questions

### 1. B and D

UCB1 is the average plus a bonus for rare visits. B has the best average (0.75), but it was visited 8 times, so its bonus is small (0.83). D's average is only 0.33, but it was visited 3 times, so its bonus is large (1.36). The sum for D (1.69) exceeds the sum for B (1.58). Three playouts are too few to call D a weak move, so the search checks it once more.

A good answer includes:

- the two terms of UCB1 and the numbers for B and D;
- the explanation that few visits mean an uncertain average;
- a remark that pure exploitation would pick B.

### 2. Statistics for the player who moved into the node

Which child to go to is decided by the player to move at the parent. That player compares the children by their own results, so a child's statistics must be counted for them. At a node where MIN is to move, the statistics of the children are MIN's results. If every node counted the result of the player at the root, MIN would pick the moves best for MAX, that is the search would assume the opponent helps. In the tic-tac-toe tests such a bug finds the one good move in 0 seeds out of 10.

A good answer includes:

- who chooses between the children, and by what;
- the effect of counting everything from the root's point of view: the opponent "helps";
- an example from the exercise (I belongs to MIN) or from the tests.

### 3. 10,000 iterations against weighted lines, 1,000 against no evaluation

A random playout is a very weak evaluation of a position: random moves by both sides do not resemble a real game. MCTS makes up for it with the number of iterations, because over time the tree replaces random moves with chosen ones. Alpha-beta without an evaluation sees only two plies and knows nothing beyond them, so MCTS with 1,000 iterations, which reach deeper, has the edge (9–0–3, and with 3,000 iterations 11–1–0). Weighted lines contain real knowledge of the game: they count threats and open lines. To catch up with it MCTS needs many more iterations, and even with 10,000 it ends mostly in draws (2–7–3).

A good answer includes:

- a remark that a random playout is a weak evaluation;
- a comparison of what the two opponents know;
- the numbers from the table in the lesson or from the notebook.

### 4. *c* = 0

Without the exploration term UCB1 is just the average. A move whose first playout ended in a loss has an average of 0 and may never be chosen again, though it was good. In the exercise with *c* = 0 selection would go to B, and D would get no chance to improve. In the notebook, in the position `O.X / ... / .X.` with 300 iterations, *c* = 0 finds the only good move in 10 seeds out of 20, and *c* = √2 in 19.

A good answer includes:

- the statement that only exploitation is left;
- the mechanism of the failure: an unlucky first playout writes a move off;
- an example from the exercise or from the notebook.

### 5. MCTS with an evaluation function

There are two main ways. The first is a shorter playout: instead of playing to the end, stop after a few moves and score the position with the evaluation function, rescaled to a number from 0 to 1. The second is a better playout policy: instead of fully random moves, choose more often the moves the evaluation function considers good. A new node can also be evaluated right when it is expanded. AlphaGo did both: a value network evaluated positions, and a policy network suggested moves.

A good answer includes:

- at least one of the two ways: an evaluation instead of a playout to the end, or a playout guided by an evaluation;
- a remark that the evaluation must be rescaled to the reward scale from 0 to 1.
