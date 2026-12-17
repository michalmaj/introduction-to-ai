**English** | [Polski](README.pl.md)

# Lesson 4.7 — A critical look at the metaphor zoo

**Optional** · Prerequisites: 4.4 Particle swarm optimization (PSO) (see the [course map](../../../COURSE_MAP.md)).

## Learning goals

After this lesson you will be able to:

- describe the critique of metaphor-based optimization methods and point out what they lack;
- rewrite a "new" algorithm in standard notation and check what is really new in it;
- work out the no free lunch theorem by hand on the smallest example and say what it does not say;
- plan a fair comparison of two methods: the same budget, many seeds, the whole distribution of results, and removing components one at a time.

## The problem

A vendor of warehouse software offers a new method: **forklift herd optimization** (FHO). According to its brochure, a herd of forklifts looks for the best spot in the hall the way experienced warehouse workers do: each forklift has its momentum, remembers its favourite spot and listens to the dispatcher's beacon. On top of that, "tired" forklifts now and then go to recharge and come back at a random spot. The enclosed article reports that on Rastrigin's function in 10 dimensions FHO beat PSO: best result 3.98 against 4.01, median of 7 runs 6.07 against 6.97.

Should we buy FHO instead of the PSO of lesson 4.4? This lesson does not care whether the metaphor is pretty. It cares about what the method really does and whether the evidence of its advantage means anything.

**FHO does not exist.** We made it up for this lesson, together with the article. The article's numbers are real, though: they are the results of the first 7 seeds, and of several recharge periods we tried, we chose the one with which FHO beat PSO on both the best result and the median. This is exactly how a careless author misleads themselves.

## Intuition

The algorithms of lessons 4.1–4.4 had their metaphors: annealing metal, evolution, ants, a flock of birds. The metaphor helped to invent them and makes them easier to remember. They are judged, however, like any other method: on the problem, with the same budget and over many runs.

After the success of these methods, hundreds more appeared, named after bats, fireflies, grey wolves, whales, water drops and musical harmony. Researchers who analysed them noticed that many are old ideas in new words. This lesson shows how to check that yourself.

## Formal model

### The metaphor zoo

Sörensen (2015) described the phenomenon directly: one "new" metaheuristic after another is described in the vocabulary of its metaphor instead of the language of optimization. This makes it hard to notice that the method is no different from known ones. Examples from the literature:

- Weyland (2010) analysed *harmony search* and compared it with evolution strategies, known since the 1960s. The title of his paper says that the research community was misled by a "novel" methodology;
- Camacho-Villalón, Dorigo and Stützle (2023) took apart six algorithms named after animals: the grey wolf, moth-flame, whale, firefly, bat and antlion algorithms. Five of them use ideas of PSO, and the antlion algorithm those of evolution strategies. Earlier (2020) they showed the same for wolves, fireflies and bats;
- Aranha and co-authors (2022) announced in the journal *Swarm Intelligence* that papers on new metaphor-based methods must use standard terminology, show useful novelty, justify the metaphor scientifically and compare the method fairly with the best known ones.

A metaphor in itself is not a mistake: ACO and PSO have metaphors too. The trouble starts when the metaphor replaces the description of the method and the evidence that it works.

### How to take a "new" algorithm apart

1. Rewrite every formula, replacing the words of the metaphor with standard symbols.
2. Compare the result with known methods. What is left when the words are gone?
3. For every component that really is new, measure what it gives: compare the method with and without it.

This is FHO in its authors' words. Each forklift has a location *L*, a momentum *M* and a favourite spot *F*, the best spot it has been at. The dispatcher sends a beacon *D*, the best spot of the whole herd. Every shift a forklift draws two moods of its driver, *μ*<sub>1</sub> and *μ*<sub>2</sub>, one number from [0, 1) per axis each, and changes its momentum:

*M* ← fatigue · *M* + 2κ · *μ*<sub>1</sub> · (*F* − *L*) + 2κ · *μ*<sub>2</sub> · (*D* − *L*),  fatigue = 0.7298, κ = 0.74809.

Then it drives: *L* ← *L* + *M*, and a forklift that reaches a wall stops at it. Every 20 shifts the forklift with the worst favourite spot goes to recharge: it gets a random location and zero momentum, forgets its favourite spot, and the new location is evaluated.

In exercise 2 you will rewrite these formulas in the notation of PSO from lesson 4.4.

### No free lunch

Wolpert and Macready (1997) proved a theorem that is often quoted and often misunderstood. Take a finite set of points and a finite set of values. A function gives each point a value, and an algorithm evaluates points one by one, never repeating one. Its result after *m* evaluations is the best value it has seen. **Averaged over all possible functions, all such algorithms have the same result**, including algorithms that choose the next point based on what they have already seen.

Why? Among all functions, every sequence of values appears at the evaluated points equally often, whichever points the algorithm chooses. The choice of points changes only on which functions the algorithm is lucky, not on how many.

What the theorem does **not** say:

- It does not say that on your problem all methods are equally good. Real problems are not "all functions": tours, schedules and halls have structure, for example close solutions have similar costs. That is exactly why the swarm of lesson 4.4 was many times better than random search on Rastrigin's function in 10 dimensions (best costs 4.0–15.9 against 64.8–89.7).
- It does not say that looking for better methods is pointless. It says that a method's advantage comes from fitting a class of problems, not from the method itself.
- It works both ways: a method that is better on one class of functions must be worse on another.

Schumacher, Vose and Whitley (2001) gave the exact condition: the equality holds on a set of functions if and only if the set is **closed under permutation**, that is, together with every function it contains all its versions with the points reordered. Functions with exactly one zero are such a set, while smooth functions (neighbouring points differ by at most 1) are not, because reordering the points breaks smoothness. In experiment 1 you will see what this means in numbers.

So nothing but experimental data speaks for FHO being better than PSO. The theorem only says that such an advantage cannot be guaranteed in advance.

### Evaluating a method fairly

- **The same budget.** Compare methods at the same number of cost evaluations, not the same number of iterations. FHO additionally evaluates every forklift after recharging.
- **Many seeds.** Random methods give different results with different seeds. Seven runs are too few to tell an advantage from chance.
- **The whole distribution.** Show all the results, or at least the median and the spread. The best of a few results tells what happens at best, not what to expect.
- **The same tuning effort.** If the new method got several tries with different parameters, the old one should get them too. Every setting that was tried should be reported.
- **Removing components one at a time.** When a method consists of a known part and a new addition, compare it with the version without the addition. The optional lesson 4.6 removes the rules of boids one at a time in the same way.

## Limitations

- **No free lunch speaks of the average over all functions.** It says nothing about a particular problem. On a given class of problems one method can be clearly better than another.
- **Rewriting a method in standard notation requires understanding it.** When a description is unclear, it is hard to tell what in the method is new.
- **A fair comparison costs a lot.** Many seeds, the same budget of evaluations and the same tuning effort mean a lot of computing. A small experiment can pick a winner by chance.

## Trace it by hand

### Worked example

Three points, each with the value 0 or 1, and a budget of two evaluations. There are 2<sup>3</sup> = 8 functions: we write them as *f*(1) *f*(2) *f*(3), from 000 to 111. The algorithm "3, then 2" evaluates point 3 first, then point 2, and its result is the smaller of the two values. Non-decreasing functions are those whose values never go down from left to right.

<!-- generated:nfl-table example=nfl_worked lang=en -->
Points 1, 2, 3 with values 0 or 1 (lower is better), two evaluations.

| f(1) f(2) f(3) | Non-decreasing? | "3, then 2" |
|---|---|---|
| 0 0 0 | yes | 0 |
| 0 0 1 | yes | 0 |
| 0 1 0 | no | 0 |
| 0 1 1 | yes | 1 |
| 1 0 0 | no | 0 |
| 1 0 1 | no | 0 |
| 1 1 0 | no | 0 |
| 1 1 1 | yes | 1 |

- Mean of the best value over all 8 functions: "3, then 2" 2/8 = 0.25.
- Mean over the 4 non-decreasing functions: "3, then 2" 2/4 = 0.5.
<!-- /generated -->

The result 1 comes up only where both evaluated points have the value 1: on 2 functions of 8. On the non-decreasing functions the same algorithm does worse, because it looks where the values are largest.

### Your turn

**Exercise 1.** The same functions and two other algorithms: "1, then 2" and "1, then 3".

<!-- generated:nfl-table example=nfl_exercise lang=en show=inputs -->
Points 1, 2, 3 with values 0 or 1 (lower is better), two evaluations.

| f(1) f(2) f(3) |
|---|
| 0 0 0 |
| 0 0 1 |
| 0 1 0 |
| 0 1 1 |
| 1 0 0 |
| 1 0 1 |
| 1 1 0 |
| 1 1 1 |
<!-- /generated -->

Write in `task.py`:

- `BEST_LEFT` and `BEST_JUMP`: each algorithm's result on each of the 8 functions, in the order of the table;
- `MEANS_ALL`: each algorithm's mean result over all 8 functions;
- `MEANS_DECREASING`: the mean result over the non-increasing functions, those with *f*(1) ≥ *f*(2) ≥ *f*(3).

**Exercise 2.** Rewrite FHO in the notation of PSO from lesson 4.4. In `FHO_AS_PSO` write, for each FHO term, the PSO symbol it stands for: `"x"`, `"v"`, `"p"`, `"g"`, `"w"`, `"c1"`, `"c2"`, `"r1"` or `"r2"`. In `TWO_KAPPA` write the number that plays the role of *c*<sub>1</sub> and *c*<sub>2</sub> in FHO.

## Common mistakes

1. **Expecting a winner over all functions.** The means over all functions differ for the two algorithms. For algorithms that do not repeat points that is impossible: that is what no free lunch says.
2. **Counting a point that was never evaluated.** The result of "1, then 2" is taken from the value at point 3. The algorithm only knows the values at the points it evaluated.
3. **Copying a table that looks the same.** The table of "1, then 3" is a copy of the table of "1, then 2". The algorithms evaluate different points, so they lose on different functions.
4. **Mixing up the two classes.** The means over the non-increasing functions are taken over the non-decreasing ones. These are two different classes, and the means on them differ.
5. **Whose best is which.** The favourite spot and the dispatcher's beacon are swapped. The favourite spot is the forklift's own best spot (*p*), and the beacon is the best spot of the whole herd (*g*).
6. **Half of the constant.** `TWO_KAPPA` holds κ = 0.74809. The mood is multiplied by 2κ, not κ.

The lesson's tests catch each of these mistakes.

## Task

### Part A: no free lunch and taking FHO apart

Fill in the constants of both exercises of "Your turn" in `task.py`. You may write the means as decimals or as fractions (`Fraction`); the test accepts them within 0.005.

This lesson has no Part B. The notebook does the full-size versions of both exercises: it works out no free lunch on 16,384 functions and compares FHO with your PSO from lesson 4.4.

### How to check

From the repository root:

```bash
uv run pytest modules/04_nature_inspired/07_metaphor_zoo
```

Each constant has its own test. When something is wrong, the test only says how many entries are wrong, not which ones.

### Acceptance criteria

- All the lesson's tests pass.
- You can explain why the means over all functions came out equal and the means over the non-increasing functions did not.
- You can answer the review questions before you look at the answers.

## What the tests do not check

- **Reasons.** The test checks only the values. Whether you understand *why* is checked by the review questions.
- **Conclusions from the experiments.** Compare your interpretation of the results with the answers in the solutions.
- **Whether recharging helps FHO.** The notebook settles that, not a test.

## Experiments

Open [experiments.ipynb](experiments.ipynb). Before each experiment write down your prediction, then check it:

1. Do three different algorithms have the same mean on all 16,384 functions? And on smooth functions and functions with a single zero?
2. Does FHO without recharging give the same numbers as PSO?
3. What does the made-up article show, and what do 20 seeds show?
4. How many evaluations does FHO use, and how many does PSO?
5. Your turn: does recharging help when placing charging stations?

## Review questions

1. According to the no free lunch theorem, averaged over all functions, all algorithms are equal. Why then was the swarm of lesson 4.4 many times better than random search on Rastrigin's function in 10 dimensions?
2. On smooth functions the spread-out order did better than local search. Why?
3. Someone shows that their method won in 7 runs out of 7. What will you ask them before you believe it?
4. What does recharging the forklifts add to FHO? How would you design an experiment that settles it?
5. The ants of ACO, and the flock of boids if you know lesson 4.6, are metaphors too. How does their use differ from FHO's?

## If you get stuck

<details>
<summary>Hint 1: the table of results</summary>

For the function 010 the algorithm "1, then 3" sees *f*(1) = 0 and *f*(3) = 0, so its result is 0. The algorithm "1, then 2" sees 0 and 1, so its result is 0 too. The result is 1 only when both evaluated points have the value 1.

</details>

<details>
<summary>Hint 2: non-increasing functions</summary>

List the functions whose values never go up from left to right. There are four: 000, 100, 110 and 111. Average over them only.

</details>

<details>
<summary>Hint 3: taking FHO apart</summary>

Write FHO's momentum rule under PSO's velocity rule, *v* ← *w* · *v* + *c*<sub>1</sub> · *r*<sub>1</sub> · (*p* − *x*) + *c*<sub>2</sub> · *r*<sub>2</sub> · (*g* − *x*), and match the terms one to one.

</details>

## Key takeaways

- A metaphor can help invent a method, but it does not replace its description or the evidence that it works. Many "new" methods turned out to be known methods in new words.
- To judge a new method, rewrite it in standard notation and check what is left that is new.
- No free lunch: averaged over all functions, algorithms that do not repeat points are equal. An advantage comes from fitting a class of problems, and the theorem says nothing about a particular problem.
- A fair comparison means the same budget of evaluations, many seeds, the whole distribution of results, the same tuning effort and removing components one at a time.

## What next

- After your own attempt, compare with the solution and answers in [solutions/04_nature_inspired/07_metaphor_zoo/](../../../solutions/04_nature_inspired/07_metaphor_zoo/).
- This is the last lesson of module 4. Go back to the [module page](../README.md) or the [course map](../../../COURSE_MAP.md).

## References

- K. Sörensen, *Metaheuristics — the metaphor exposed*, International Transactions in Operational Research 22(1), 2015, pp. 3–18.
- D. Weyland, *A rigorous analysis of the harmony search algorithm: how the research community can be misled by a "novel" methodology*, International Journal of Applied Metaheuristic Computing 1(2), 2010, pp. 50–60.
- C. L. Camacho Villalón, T. Stützle, M. Dorigo, *Grey wolf, firefly and bat algorithms: three widespread algorithms that do not contain any novelty*, in: *Swarm Intelligence — ANTS 2020*, LNCS 12421, Springer, 2020, pp. 121–133.
- C. L. Camacho-Villalón, M. Dorigo, T. Stützle, *Exposing the grey wolf, moth-flame, whale, firefly, bat, and antlion algorithms: six misleading optimization techniques inspired by bestial metaphors*, International Transactions in Operational Research 30(6), 2023, pp. 2945–2971.
- C. Aranha et al., *Metaphor-based metaheuristics, a call for action: the elephant in the room*, Swarm Intelligence 16, 2022, pp. 1–6.
- D. H. Wolpert, W. G. Macready, *No free lunch theorems for optimization*, IEEE Transactions on Evolutionary Computation 1(1), 1997, pp. 67–82.
- C. Schumacher, M. D. Vose, L. D. Whitley, *The no free lunch and problem description length*, in: *Proceedings of the Genetic and Evolutionary Computation Conference (GECCO-2001)*, Morgan Kaufmann, 2001, pp. 565–570.
