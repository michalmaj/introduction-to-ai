**English** | [Polski](README.pl.md)

# Lesson 3.8 — Monte Carlo tree search

**Optional** · Prerequisites: 3.3 Evaluation functions and depth limits (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe the four phases of Monte Carlo tree search: selection, expansion, simulation and back-propagation;
- compute UCB1 by hand and trace one iteration on a small tree;
- implement MCTS with random playouts and a repeatable seed;
- explain the trade-off between exploration and exploitation, and when MCTS beats alpha-beta and when it loses.

## The problem

The alpha-beta of lesson 3.3 needs an evaluation function. For the 5 × 5 game we built one from lines, but in many games nobody knows how to write a good evaluation of a position. For years this was the case in Go: a 19 × 19 board, about 250 moves in a typical position, and who stands better depends on subtle patterns of stones. The best programs played at an amateur level.

The breakthrough came from a different idea. If we cannot evaluate a position, let us play many games from it with random moves and count how often we win. Monte Carlo tree search (MCTS) turns this idea into an algorithm that decides by itself which moves to check more often. AlphaGo, which in 2016 beat Lee Sedol, one of the best players in the world, was built on MCTS. Instead of purely random moves it used neural networks, but the skeleton of the search was the same as in this lesson.

## Intuition

Imagine you have three moves in a position and do not know which is good. You play a few random games from each. From the first you win 6 out of 10, from the second 3 out of 10. It pays to play further games more often from the first move, because it is probably better, but not only from it, because the second may have been unlucky. This is the trade-off between **exploitation**, playing what looks best, and **exploration**, checking what we know little about.

MCTS applies this idea at every level of the tree. It builds the tree step by step. In each iteration it goes down along promising moves, adds one new node, plays one random game from it and records the result in the nodes on its way. After many iterations it plays the move it visited most often.

## Formal model and pseudocode

### Node statistics

A node of the MCTS tree is an object of the class `Node` from `introai.games.mcts`. It stores:

- `visits`, N(*n*): how many playouts went through the node;
- `total`, U(*n*): the sum of their results for the player who made the move into this node, that is the player to move at its parent. A win gives 1, a draw 0.5 and a loss 0;
- `untried`: the moves whose children have not been added yet, in `actions` order; in a terminal state the list is empty;
- `children`, `parent`, `move` (the move from the parent to the node) and `state`.

Why count the result for the player at the parent? Because that player chooses between the children. At a node where MIN is to move, MIN compares the children by its own wins, not by MAX's. The ratio U(*n*) / N(*n*) is the average result of the move to *n* from the point of view of whoever chooses it. The root has no parent, so its `total` is not used.

### The four phases

One iteration has four steps:

1. **Selection (SELECT).** Start at the root. While the node has no untried moves and has children, go to the child with the largest UCB1. You stop at a node that still has an untried move, or at a terminal node.
2. **Expansion (EXPAND).** Take one untried move of that node, remove it from `untried`, add its child and go to it. In this lesson we take the first move in `actions` order. That matters in the exercise by hand; the tests accept any choice (a random one is discussed in "What the tests do not check"). A terminal node stays as it is.
3. **Simulation (SIMULATE).** From the new node play the game to the end with moves chosen at random, each with the same probability. Such a game is called a playout.
4. **Back-propagation (BACK-PROPAGATE).** Going from the new node up to the root, add 1 to each node's `visits`, and add to its `total` the result of the playout for the player who made the move into that node.

After the last iteration we play the move to the root's child with the most visits.

### UCB1

Selection uses the UCB1 formula (*upper confidence bound*):

$$
\text{UCB1}(n) = \frac{U(n)}{N(n)} + c \cdot \sqrt{\frac{\ln N(\text{PARENT}(n))}{N(n)}}.
$$

The first term is about exploitation: it is the average result of the move. The second is about exploration: it grows when the parent has been visited often and the child itself rarely. The constant *c* sets the balance between them. Theory suggests *c* = √2, and we use that value by default. The formula comes from the multi-armed bandit problem, which comes back in [lesson 8.1](../../08_reinforcement_learning/01_bandits/README.md).

### Pseudocode

```text
MCTS-SEARCH(game, state, iterations, seed, c):
    rng ← a random number generator with seed `seed`
    root ← a new node with state `state`
    repeat `iterations` times:
        leaf ← SELECT(root, c)
        child ← EXPAND(game, leaf)
        terminal ← SIMULATE(game, child.state, rng)
        BACK-PROPAGATE(game, child, terminal)
    return (the move of the root's child with the largest visits, root)

SELECT(n, c):
    while n.untried is empty and n.children is not empty:
        n ← the child of n with the largest UCB1 with constant c
    return n

EXPAND(game, n):
    if n.untried is empty: return n
    a ← the first move of n.untried, removed from the list
    add to n.children a new node with state game.result(n.state, a), parent n and move a
    return that node

SIMULATE(game, s, rng):
    while s is not a terminal state:
        s ← game.result(s, a move drawn by rng from game.actions(s))
    return s

BACK-PROPAGATE(game, n, terminal):
    while n exists:
        n.visits ← n.visits + 1
        if n has a parent:
            p ← game.to_move(the state of n's parent)
            n.total ← n.total + (game.utility(terminal, p) + 1) / 2
        n ← the parent of n
```

The expression (utility + 1) / 2 turns the utilities −1, 0 and 1 into the rewards 0, 0.5 and 1.

### Randomness and repeatability

MCTS is a random algorithm: with another seed it builds another tree and sometimes picks another move. So that a result can be repeated, all randomness comes from one generator `random.Random(seed)`, made once in `mcts_search` and passed to `simulate`. The `random` module without a generator of its own uses a shared state that any other code in the program changes, so two searches with the same seed would give different results.

### An anytime algorithm

MCTS can be stopped after any iteration and play the most visited move right away. More time gives a better move, but any moment gives some move. Such algorithms are called anytime algorithms. The alpha-beta of lesson 3.3 needs iterative deepening for that.

### Limitations

- **Tactical traps.** Random playouts are poor at spotting positions where one specific move of the opponent wins. Among many random continuations that one happens rarely, so MCTS needs many iterations to notice it.
- **Knowledge of the game beats the number of iterations.** On the 5 × 5 board (four in a row) MCTS with random playouts played matches of 12 games against alpha-beta at depth 2, once without an evaluation function, once with the weighted-lines evaluation of lesson 3.3. MCTS's results (wins–draws–losses):

  | Opponent | 100 iterations | 300 | 1,000 | 3,000 | 10,000 |
  |---|---|---|---|---|---|
  | alpha-beta without evaluation | 6–3–3 | 6–3–3 | 9–0–3 | 11–1–0 | |
  | alpha-beta with weighted lines | 1–0–11 | 1–2–9 | 2–2–8 | 3–5–4 | 2–7–3 |

  Against an opponent who knows nothing about the game, MCTS wins most games from about 1,000 iterations. Against an opponent with a good evaluation, even 10,000 iterations give mostly draws. A random playout is a very simple evaluation of a position.
- **The results depend on the seed.** With few iterations two seeds can pick different moves. The lesson's tests therefore use fixed seeds and thresholds with a margin.

## Trace it by hand

### Worked example

This is what an MCTS tree looks like after 10 iterations in a small game written as a tree, as in lesson 3.1. ▲ and ▼ mark who is to move at a node. The numbers U/N at a node are its statistics, counted for the player who moved into the node, that is for the player at its parent. The root shows only N. Dashed nodes are untried moves. The lowest level of the game tree is terminal states; the leaf K is worth 0, a draw.

<!-- generated:mcts-tree example=mcts_worked -->
```mermaid
graph TD
    A["▲ A 10"] --> B["▼ B 3/4"]
    A --> C["▼ C 1/3"]
    A --> D["▼ D 1/3"]
    B --> E["▲ E 0/1"]
    B --> F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E -.-> K(["K"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class K,L,N,O,P,Q,R,S,T,U,V untried
```
<!-- /generated -->

**Selection.** At the root A, MAX chooses by comparing the statistics of B, C and D, which are counted for MAX. N(A) = 10:

- UCB1(B) = 3/4 + √2 · √(ln 10 / 4) ≈ 0.750 + 1.073 = 1.823;
- UCB1(C) = 1/3 + √2 · √(ln 10 / 3) ≈ 0.333 + 1.239 = 1.572;
- UCB1(D) = 1/3 + √2 · √(ln 10 / 3) ≈ 1.572.

Selection goes to B. B has no untried moves, so selection goes on. At B, MIN chooses, and the statistics of E and F are counted for MIN. N(B) = 4:

- UCB1(E) = 0/1 + √2 · √(ln 4 / 1) ≈ 0 + 1.665 = 1.665;
- UCB1(F) = 0/2 + √2 · √(ln 4 / 2) ≈ 0 + 1.177 = 1.177.

Selection goes to E. MIN lost the only playout through E, but E was visited only once, so the exploration term wins. E has the untried moves K and L, so selection stops here. The numbers on the edges are UCB1 values, and the thick edges are the path of selection:

<!-- generated:mcts-tree example=mcts_worked show=ucb -->
```mermaid
graph TD
    A["▲ A 10"] ==>|1.82| B["▼ B 3/4"]
    A -->|1.57| C["▼ C 1/3"]
    A -->|1.57| D["▼ D 1/3"]
    B ==>|1.67| E["▲ E 0/1"]
    B -->|1.18| F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E -.-> K(["K"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class K,L,N,O,P,Q,R,S,T,U,V untried
```
<!-- /generated -->

**Expansion.** The first untried move of E is K, so the node K enters the tree.

**Simulation.** K is a terminal state, so the playout ends at once in a draw.

**Back-propagation.** A draw gives everyone the reward 0.5. Every node on the way from K to A gets one more visit, and each except the root adds 0.5 to its total: K now has 0.5/1, E 0.5/2, B 3.5/5, and A has 11 visits. The changed nodes are in bold:

<!-- generated:mcts-tree example=mcts_worked show=after -->
```mermaid
graph TD
    A["▲ A 11"] --> B["▼ B 3.5/5"]
    A --> C["▼ C 1/3"]
    A --> D["▼ D 1/3"]
    B --> E["▲ E 0.5/2"]
    B --> F["▲ F 0/2"]
    C --> G["▲ G 1/1"]
    C --> H["▲ H 1/1"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    E --> K(["K 0.5/1"])
    E -.-> L(["L"])
    F --> M(["M 1/1"])
    F -.-> N(["N"])
    G -.-> O(["O"])
    G -.-> P(["P"])
    H -.-> Q(["Q"])
    H -.-> R(["R"])
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class L,N,O,P,Q,R,S,T,U,V untried
    classDef changed stroke-width:3px,font-weight:bold
    class A,B,E,K changed
```
<!-- /generated -->

### Your turn

This is the exercise tree after 16 iterations. The subtrees of B and C are not drawn, because they do not matter in this iteration. The leaves S, T, U and V are terminal states: S and U are wins for MAX, T is a loss for MAX, and V is a draw.

<!-- generated:mcts-tree example=mcts_exercise -->
```mermaid
graph TD
    A["▲ A 16"] --> B["▼ B 6/8"]
    A --> C["▼ C 2/5"]
    A --> D["▼ D 1/3"]
    B -.- B_rest["⋯"]
    C -.- C_rest["⋯"]
    D --> I["▲ I 1/1"]
    D --> J["▲ J 0/1"]
    I -.-> S(["S"])
    I -.-> T(["T"])
    J -.-> U(["U"])
    J -.-> V(["V"])
    classDef untried stroke-dasharray: 5 4
    class B_rest,C_rest,S,T,U,V untried
```
<!-- /generated -->

Trace one iteration, with *c* = √2:

1. Compute UCB1 of the nodes B, C and D, rounded to two decimal places, and write them into `UCB_AT_ROOT`.
2. Write into `SELECTED_PATH` the nodes selection passes through, from the root to the node where it stops.
3. Finish the iteration: expansion, simulation and back-propagation. Write into `STATS_AFTER` the pairs (U, N) of all nodes below the root: the drawn B, C, D, I, J and the node added by expansion.

## Properties

| | MCTS with UCB1 |
|---|---|
| Time | proportional to the number of iterations times the length of a playout; you choose the number of iterations |
| Memory | one node per iteration |
| Optimality | as the number of iterations goes to infinity, the choice at the root converges to the minimax move; with a finite number there is no guarantee |
| Knowledge of the game | none beyond the rules: it needs no evaluation function |
| Can be stopped at any moment | yes |

A thousand iterations from the empty board take the reference version about 0.02 s in tic-tac-toe and about 0.1 s on the 5 × 5 board.

## Common mistakes

1. **No exploration term.** UCB1 is only the average result U/N. A move that lost its first playout never gets a second chance, and the search gets stuck on a move that happened to be lucky.
2. **The logarithm of the wrong visits.** The exploration term has ln N(*n*) instead of ln N(parent). The bonus for rare visits then stops working: a child visited once gets a bonus of 0, because ln 1 = 0, and the bonus does not grow as the parent is visited more and more.
3. **Selection only one level deep.** Selection takes the root's child with the largest UCB1 and stops at once, even when that child has no untried moves. The tree grows no deeper than two levels, so further moves are decided by random playouts alone. It is nearly plain random playouts from the root (flat Monte Carlo).
4. **The move stays untried.** Expansion adds a child but does not remove its move from `untried`. The same move is added many times, and the node never runs out of untried moves.
5. **A playout that is not random.** Simulation always plays the first legal move instead of a random one. All playouts from a node are then the same and say nothing about how good the position is.
6. **Randomness from the random module.** Simulation draws moves with `random.choice` instead of `rng.choice`. A search with the same seed gives a different result every time, so it cannot be repeated or checked.
7. **Every reward for the root player.** Back-propagation adds to every node the result of the player to move at the root. At nodes where the opponent chooses, selection then looks for the moves best for us, not for them. The search assumes the opponent helps us and misses their most dangerous replies.
8. **A draw counted as a loss.** A draw gives 0 instead of 0.5. Moves that surely draw then look like losses, and the search prefers risk.
9. **The constant *c* gets lost.** `mcts_search` is given `c` but calls `select(root)` without it, so selection always uses the default √2. The search works, but changing *c* has no effect, and experiment 4 of the notebook shows the same result everywhere.

The lesson's tests catch each of these mistakes.

## Task

### Part A: one iteration by hand

Fill in the dictionaries `UCB_AT_ROOT` and `STATS_AFTER` and the list `SELECTED_PATH` in `task.py` for the tree of the "Your turn" section. The test accepts UCB1 values to within 0.005.

### Part B: implementation

Implement six functions in `task.py`. The class `Node` is given:

- `ucb1(node, c)`: the UCB1 value of a visited node that has a parent;
- `select(node, c)`: selection from `node` downwards; returns the node where it stopped;
- `expand(game, node)`: adds the child of one untried move and returns it; returns a terminal node unchanged;
- `simulate(game, state, rng)`: a playout with random moves chosen by `rng`; returns the terminal state;
- `backpropagate(game, node, terminal)`: counts the playout that ended in `terminal` in every node from `node` up to the root;
- `mcts_search(game, state, iterations, seed, c)`: makes `random.Random(seed)` and the root, runs `iterations` iterations, passing `c` on to selection, and returns a pair `(move, root)`. The move leads to the root's child with the most visits; when the game is already over, it is `None`.

By default *c* = √2. The tests check each function on its own on small trees, and the whole search with fixed seeds: in tic-tac-toe positions where only one move does not lose, it must find that move in at least 9 seeds out of 10.

`task.py` does not import `introai.games.reference`.

### How to check

From the repository root:

```bash
uv run pytest modules/03_games_and_csp/08_mcts
```

The failure messages say which property is broken. Start with the tests of the single functions: if they pass but the search does not find good moves, check whose rewards back-propagation adds.

### Acceptance criteria

- All of the lesson's tests pass.
- You can answer the review questions before looking at the answers.

## What the tests do not check

- **Playing strength beyond a few positions.** The tests check five positions. An MCTS that passes them may play poorly in others.
- **Speed.** Slow code passes if it fits in the step limit. In the notebook's matches it will get in your way.
- **The choice of the untried move.** The tests accept any way, a random one too, as long as it uses the same `rng`. The tests call `expand(game, node)` without a generator, so if you want to draw at random, give `expand` a parameter `rng=None` and pass it on from `mcts_search`.
- **Understanding.** Passing tests do not prove that you can explain why selection in the exercise takes the path it takes.
- **Workarounds of the import ban.** The test detects a plain import of `introai.games.reference`, but not every trick.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. How many iterations does MCTS need to find the one good move in three positions in most seeds?
2. How are the visits of the root's children spread over the empty board after 1,000 and 10,000 iterations?
3. How does MCTS play on the 5 × 5 board against alpha-beta without an evaluation and with weighted lines?
4. How does the exploration constant *c* affect whether MCTS finds the only good move?

## Review questions

1. Compare the nodes B and D in the exercise. Which term of UCB1 decides the choice at the root, and why?
2. Why are a node's statistics counted for the player who made the move into it, and not for the player at the root?
3. Why does MCTS need about 10,000 iterations to keep up with alpha-beta at depth 2 with weighted lines, while against alpha-beta without an evaluation it wins from about 1,000?
4. What happens with *c* = 0? Give an example from the exercise or from the notebook.
5. How could MCTS make use of an evaluation function from lesson 3.3?

## If you get stuck

<details>
<summary>Hint 1: where to start</summary>

Write the functions in order and run the tests after each: `ucb1`, `select`, `expand`, `simulate`, `backpropagate`, and finally `mcts_search`, which only calls them. Each of the first five has a few lines. The pseudocode of the "Formal model" section matches them almost line by line.

</details>

<details>
<summary>Hint 2: back-propagation</summary>

The player whose result you add to `node.total` is `game.to_move(node.parent.state)`: the one who chose the move to `node`. Their reward is `(game.utility(terminal, player) + 1) / 2`. The root gets only the visit. The loop `while node is not None:` ends at the root, because its `parent` is `None`.

</details>

<details>
<summary>Hint 3: the search does not find good moves</summary>

Check in turn: does `select` go down the tree, not just one level; does `expand` remove the move from `untried`; does back-propagation add the reward of the player at the parent, not of the player at the root. If results change between runs with the same seed, somewhere you use the `random` module instead of `rng`.

</details>

## Key takeaways

- MCTS builds the tree step by step, in iterations made of selection, expansion, simulation and back-propagation.
- UCB1 combines the average result of a move with a bonus for rare visits. The constant *c* sets how much exploration the search gets.
- A node's statistics are counted for the player who moved into it. That way each player chooses the moves best for themselves.
- MCTS needs no evaluation function and can be stopped at any moment, but against a good evaluation, knowledge of the game often beats the number of iterations.
- A random algorithm can be checked and repeated if all its randomness comes from one seeded generator.

## What next

- After your own attempt, compare with the solution and answers in [solutions/03_games_and_csp/08_mcts/](../../../solutions/03_games_and_csp/08_mcts/).
- This is the last lesson on games. The trade-off between exploration and exploitation comes back in module 8, in [lesson 8.1](../../08_reinforcement_learning/01_bandits/README.md) on multi-armed bandits, where the UCB1 formula comes from.

## References

- S. Russell, P. Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed., Pearson, 2020, sec. 5.4 (Monte Carlo tree search).
- L. Kocsis, C. Szepesvári, *Bandit based Monte-Carlo planning*, in *Machine Learning: ECML 2006*, LNCS 4212, Springer, 2006, pp. 282–293.
- C. B. Browne et al., *A survey of Monte Carlo tree search methods*, IEEE Transactions on Computational Intelligence and AI in Games 4(1), 2012, pp. 1–43.
- D. Silver et al., *Mastering the game of Go with deep neural networks and tree search*, Nature 529, 2016, pp. 484–489.
