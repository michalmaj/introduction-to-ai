**English** | [Polski](COURSE_MAP.pl.md)

# Course map

Generated from `course.toml` — do not edit by hand. **Core** lessons form the minimal path, **optional** lessons extend it. Lessons marked “planned” do not exist yet.

## M0 · Getting started

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 0.1 | [Setup and how to use the course](modules/00_start/01_setup/README.md) | core | — | ready |

## M1 · Agents and problem representation

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 1.1 | [What is AI](modules/01_agents/01_what_is_ai/README.md) | core | 0.1 | ready |
| 1.2 | [Agents and environments](modules/01_agents/02_agents_and_environments/README.md) | core | 1.1 | ready |
| 1.3 | [Agent types and problem formulation](modules/01_agents/03_problem_formulation/README.md) | core | 1.2 | ready |
| 1.4 | [A short history of AI](modules/01_agents/04_history_of_ai/README.md) | optional | 1.3 | ready |

## M2 · Search

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 2.1 | [State spaces and search trees](modules/02_search/01_state_space/README.md) | core | 1.3 | ready |
| 2.2 | [BFS and DFS](modules/02_search/02_bfs_dfs/README.md) | core | 2.1 | ready |
| 2.3 | [Uniform-cost search (UCS)](modules/02_search/03_uniform_cost_search/README.md) | core | 2.2 | ready |
| 2.4 | [Heuristics, greedy best-first search and A*](modules/02_search/04_heuristics_and_a_star/README.md) | core | 2.3 | ready |
| 2.5 | [Comparing search strategies](modules/02_search/05_comparing_strategies/README.md) | core | 2.4 | ready |
| 2.6 | [Iterative deepening](modules/02_search/06_iterative_deepening/README.md) | optional | 2.5 | ready |
| 2.7 | [Designing heuristics](modules/02_search/07_designing_heuristics/README.md) | optional | 2.5 | ready |

## M3 · Games and constraint satisfaction

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 3.1 | [Games and minimax](modules/03_games_and_csp/01_minimax/README.md) | core | 2.5 | ready |
| 3.2 | [Alpha-beta pruning](modules/03_games_and_csp/02_alpha_beta/README.md) | core | 3.1 | ready |
| 3.3 | [Evaluation functions and depth limits](modules/03_games_and_csp/03_evaluation_functions/README.md) | core | 3.2 | ready |
| 3.4 | [Modelling constraint satisfaction problems](modules/03_games_and_csp/04_csp_modelling/README.md) | core | 2.5 | ready |
| 3.5 | [Backtracking with heuristics and forward checking](modules/03_games_and_csp/05_backtracking/README.md) | core | 3.4 | ready |
| 3.6 | [Constraint propagation with AC-3](modules/03_games_and_csp/06_ac3/README.md) | optional | 3.5 | ready |
| 3.7 | [Expectimax: games with chance](modules/03_games_and_csp/07_expectimax/README.md) | optional | 3.3 | ready |
| 3.8 | [Monte Carlo tree search](modules/03_games_and_csp/08_mcts/README.md) | optional | 3.3 | ready |

## M4 · Nature-inspired algorithms

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 4.1 | [Local search and simulated annealing](modules/04_nature_inspired/01_local_search/README.md) | core | 2.5 | ready |
| 4.2 | [Genetic algorithms](modules/04_nature_inspired/02_genetic_algorithms/README.md) | core | 4.1 | ready |
| 4.3 | [Ant colony optimization (ACO)](modules/04_nature_inspired/03_ant_colony_optimization/README.md) | core | 4.2 | ready |
| 4.4 | [Particle swarm optimization (PSO)](modules/04_nature_inspired/04_particle_swarm/README.md) | optional | 4.3 | ready |
| 4.5 | [A genetic algorithm for scheduling](modules/04_nature_inspired/05_ga_for_scheduling/README.md) | optional | 4.3, 3.5 | ready |
| 4.6 | [Boids and emergence](modules/04_nature_inspired/06_boids/README.md) | optional | 4.3 | ready |
| 4.7 | [A critical look at the metaphor zoo](modules/04_nature_inspired/07_metaphor_zoo/README.md) | optional | 4.4 | ready |

## M5 · Knowledge, logic and inference

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 5.1 | [Knowledge representation and propositional logic](modules/05_knowledge_and_logic/01_propositional_logic/README.md) | core | 1.3 | ready |
| 5.2 | [Rules and forward chaining](modules/05_knowledge_and_logic/02_forward_chaining/README.md) | core | 5.1 | ready |
| 5.3 | [Backward chaining and an expert system](modules/05_knowledge_and_logic/03_backward_chaining/README.md) | core | 5.2 | ready |
| 5.4 | [Resolution](modules/05_knowledge_and_logic/04_resolution/README.md) | optional | 5.3 | ready |
| 5.5 | [Introduction to first-order logic](modules/05_knowledge_and_logic/05_first_order_logic/README.md) | optional | 5.3 | ready |

## M6 · Uncertainty and probability

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 6.1 | [Conditional probability and Bayes' rule](modules/06_uncertainty/01_bayes_rule/README.md) | core | 0.1 | ready |
| 6.2 | [Probabilistic inference and Bayesian networks](modules/06_uncertainty/02_bayesian_networks/README.md) | core | 6.1 | ready |
| 6.3 | [Decisions under uncertainty](modules/06_uncertainty/03_expected_utility/README.md) | core | 6.2 | ready |
| 6.4 | [Robot localization with a Bayes filter](modules/06_uncertainty/04_bayes_filter/README.md) | optional | 6.3 | ready |
| 6.5 | [Value of information](modules/06_uncertainty/05_value_of_information/README.md) | optional | 6.3 | ready |
| 6.6 | [Naive Bayes classifier](modules/06_uncertainty/06_naive_bayes/README.md) | optional | 6.3 | ready |

## M7 · Machine learning and neural network basics

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 7.1 | [Learning from data and kNN](modules/07_machine_learning/01_learning_from_data/README.md) | core | 5.3 | ready |
| 7.2 | [Generalization and overfitting](modules/07_machine_learning/02_generalization/README.md) | core | 7.1 | ready |
| 7.3 | [The perceptron and a small neural network](modules/07_machine_learning/03_perceptron/README.md) | core | 7.2 | ready |
| 7.4 | [k-means clustering](modules/07_machine_learning/04_k_means/README.md) | optional | 7.3 | ready |
| 7.5 | [Decision trees](modules/07_machine_learning/05_decision_trees/README.md) | optional | 7.3 | ready |
| 7.6 | [Linear regression](modules/07_machine_learning/06_linear_regression/README.md) | optional | 7.3 | ready |
| 7.7 | [Neuroevolution](modules/07_machine_learning/07_neuroevolution/README.md) | optional | 7.3, 4.2 | ready |

## M8 · Reinforcement learning

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 8.1 | [Exploration and exploitation: multi-armed bandits](modules/08_reinforcement_learning/01_bandits/README.md) | core | 2.5, 6.3 | ready |
| 8.2 | [MDPs and Q-learning](modules/08_reinforcement_learning/02_q_learning/README.md) | core | 8.1 | ready |
| 8.3 | [Value iteration](modules/08_reinforcement_learning/03_value_iteration/README.md) | optional | 8.2 | ready |
| 8.4 | [Reward shaping and unintended behaviour](modules/08_reinforcement_learning/04_reward_shaping/README.md) | optional | 8.2 | ready |

## M9 · Modern AI and responsibility

| ID | Lesson | Type | Requires | Status |
|---|---|---|---|---|
| 9.1 | [Generative and language models](modules/09_modern_ai/01_language_models/README.md) | core | 6.3, 7.3 | ready |
| 9.2 | [Limits and responsibility](modules/09_modern_ai/02_limits_and_responsibility/README.md) | core | 9.1 | ready |
| 9.3 | [Tokenization](modules/09_modern_ai/03_tokenization/README.md) | optional | 9.2 | ready |
| 9.4 | [Evaluating AI answers](modules/09_modern_ai/04_evaluating_ai_answers/README.md) | optional | 9.2 | ready |
