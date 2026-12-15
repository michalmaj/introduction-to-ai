[English](COURSE_MAP.md) | **Polski**

# Mapa kursu

Plik generowany z `course.toml` — nie edytuj go ręcznie. Lekcje **core** tworzą ścieżkę minimalną, lekcje **opcjonalne** ją rozszerzają. Lekcje „w przygotowaniu” jeszcze nie istnieją.

## M0 · Start

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 0.1 | [Instalacja i praca z samouczkiem](modules/00_start/01_setup/README.pl.md) | core | — | gotowa |

## M1 · Agenci i reprezentacja problemu

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 1.1 | [Czym jest AI](modules/01_agents/01_what_is_ai/README.pl.md) | core | 0.1 | gotowa |
| 1.2 | [Agent i środowisko](modules/01_agents/02_agents_and_environments/README.pl.md) | core | 1.1 | gotowa |
| 1.3 | [Typy agentów i sformułowanie problemu](modules/01_agents/03_problem_formulation/README.pl.md) | core | 1.2 | gotowa |
| 1.4 | [Krótka historia AI](modules/01_agents/04_history_of_ai/README.pl.md) | opcjonalna | 1.3 | gotowa |

## M2 · Przeszukiwanie

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 2.1 | [Przestrzeń stanów i drzewo przeszukiwania](modules/02_search/01_state_space/README.pl.md) | core | 1.3 | gotowa |
| 2.2 | [BFS i DFS](modules/02_search/02_bfs_dfs/README.pl.md) | core | 2.1 | gotowa |
| 2.3 | [Przeszukiwanie kosztowe (UCS)](modules/02_search/03_uniform_cost_search/README.pl.md) | core | 2.2 | gotowa |
| 2.4 | [Heurystyki, greedy best-first i A*](modules/02_search/04_heuristics_and_a_star/README.pl.md) | core | 2.3 | gotowa |
| 2.5 | [Porównanie strategii przeszukiwania](modules/02_search/05_comparing_strategies/README.pl.md) | core | 2.4 | gotowa |
| 2.6 | [Iteracyjne pogłębianie](modules/02_search/06_iterative_deepening/README.pl.md) | opcjonalna | 2.5 | gotowa |
| 2.7 | [Projektowanie heurystyk](modules/02_search/07_designing_heuristics/README.pl.md) | opcjonalna | 2.5 | gotowa |

## M3 · Gry i problemy z ograniczeniami

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 3.1 | [Gry i minimax](modules/03_games_and_csp/01_minimax/README.pl.md) | core | 2.5 | gotowa |
| 3.2 | [Przycinanie alfa-beta](modules/03_games_and_csp/02_alpha_beta/README.pl.md) | core | 3.1 | gotowa |
| 3.3 | [Funkcje oceny i ograniczona głębokość](modules/03_games_and_csp/03_evaluation_functions/README.pl.md) | core | 3.2 | gotowa |
| 3.4 | [Modelowanie problemów z ograniczeniami](modules/03_games_and_csp/04_csp_modelling/README.pl.md) | core | 2.5 | gotowa |
| 3.5 | [Backtracking z heurystykami i forward checking](modules/03_games_and_csp/05_backtracking/README.pl.md) | core | 3.4 | gotowa |
| 3.6 | [Propagacja ograniczeń AC-3](modules/03_games_and_csp/06_ac3/README.pl.md) | opcjonalna | 3.5 | gotowa |
| 3.7 | [Expectimax: gry z losowością](modules/03_games_and_csp/07_expectimax/README.pl.md) | opcjonalna | 3.3 | gotowa |
| 3.8 | [Monte Carlo Tree Search](modules/03_games_and_csp/08_mcts/README.pl.md) | opcjonalna | 3.3 | gotowa |

## M4 · Algorytmy inspirowane naturą

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 4.1 | [Przeszukiwanie lokalne i symulowane wyżarzanie](modules/04_nature_inspired/01_local_search/README.pl.md) | core | 2.5 | gotowa |
| 4.2 | [Algorytmy genetyczne](modules/04_nature_inspired/02_genetic_algorithms/README.pl.md) | core | 4.1 | gotowa |
| 4.3 | [Optymalizacja mrowiskowa (ACO)](modules/04_nature_inspired/03_ant_colony_optimization/README.pl.md) | core | 4.2 | gotowa |
| 4.4 | [Optymalizacja rojem cząstek (PSO)](modules/04_nature_inspired/04_particle_swarm/README.pl.md) | opcjonalna | 4.3 | gotowa |
| 4.5 | [Algorytm genetyczny dla harmonogramu](modules/04_nature_inspired/05_ga_for_scheduling/README.pl.md) | opcjonalna | 4.3, 3.5 | gotowa |
| 4.6 | [Boidy i emergencja](modules/04_nature_inspired/06_boids/README.pl.md) | opcjonalna | 4.3 | gotowa |
| 4.7 | [Krytycznie o „zoo metafor”](modules/04_nature_inspired/07_metaphor_zoo/README.pl.md) | opcjonalna | 4.4 | gotowa |

## M5 · Wiedza, logika i wnioskowanie

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 5.1 | [Reprezentacja wiedzy i logika zdań](modules/05_knowledge_and_logic/01_propositional_logic/README.pl.md) | core | 1.3 | gotowa |
| 5.2 | [Reguły i wnioskowanie w przód](modules/05_knowledge_and_logic/02_forward_chaining/README.pl.md) | core | 5.1 | gotowa |
| 5.3 | [Wnioskowanie wstecz i system ekspertowy](modules/05_knowledge_and_logic/03_backward_chaining/README.pl.md) | core | 5.2 | gotowa |
| 5.4 | [Rezolucja](modules/05_knowledge_and_logic/04_resolution/README.pl.md) | opcjonalna | 5.3 | gotowa |
| 5.5 | [Wprowadzenie do logiki pierwszego rzędu](modules/05_knowledge_and_logic/05_first_order_logic/README.pl.md) | opcjonalna | 5.3 | gotowa |

## M6 · Niepewność i prawdopodobieństwo

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 6.1 | [Prawdopodobieństwo warunkowe i twierdzenie Bayesa](modules/06_uncertainty/01_bayes_rule/README.pl.md) | core | 0.1 | gotowa |
| 6.2 | [Wnioskowanie probabilistyczne i sieci bayesowskie](modules/06_uncertainty/02_bayesian_networks/README.pl.md) | core | 6.1 | gotowa |
| 6.3 | [Decyzje przy niepewności](modules/06_uncertainty/03_expected_utility/README.pl.md) | core | 6.2 | gotowa |
| 6.4 | [Lokalizacja robota filtrem Bayesa](modules/06_uncertainty/04_bayes_filter/README.pl.md) | opcjonalna | 6.3 | gotowa |
| 6.5 | [Wartość informacji](modules/06_uncertainty/05_value_of_information/README.pl.md) | opcjonalna | 6.3 | gotowa |
| 6.6 | [Naiwny klasyfikator Bayesa](modules/06_uncertainty/06_naive_bayes/README.pl.md) | opcjonalna | 6.3 | gotowa |

## M7 · Podstawy uczenia maszynowego i sieci neuronowych

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 7.1 | [Uczenie z danych i kNN](modules/07_machine_learning/01_learning_from_data/README.pl.md) | core | 5.3 | gotowa |
| 7.2 | [Generalizacja i przeuczenie](modules/07_machine_learning/02_generalization/README.pl.md) | core | 7.1 | gotowa |
| 7.3 | [Perceptron i mała sieć neuronowa](modules/07_machine_learning/03_perceptron/README.pl.md) | core | 7.2 | gotowa |
| 7.4 | [Grupowanie k-means](modules/07_machine_learning/04_k_means/README.pl.md) | opcjonalna | 7.3 | gotowa |
| 7.5 | [Drzewa decyzyjne](modules/07_machine_learning/05_decision_trees/README.pl.md) | opcjonalna | 7.3 | gotowa |
| 7.6 | [Regresja liniowa](modules/07_machine_learning/06_linear_regression/README.pl.md) | opcjonalna | 7.3 | gotowa |
| 7.7 | [Neuroewolucja](modules/07_machine_learning/07_neuroevolution/README.pl.md) | opcjonalna | 7.3, 4.2 | gotowa |

## M8 · Uczenie ze wzmocnieniem

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 8.1 | [Eksploracja i eksploatacja: wielorękie bandyty](modules/08_reinforcement_learning/01_bandits/README.pl.md) | core | 2.5, 6.3 | gotowa |
| 8.2 | [MDP i Q-learning](modules/08_reinforcement_learning/02_q_learning/README.pl.md) | core | 8.1 | gotowa |
| 8.3 | [Iteracja wartości](modules/08_reinforcement_learning/03_value_iteration/README.pl.md) | opcjonalna | 8.2 | gotowa |
| 8.4 | [Kształtowanie nagrody i niezamierzone zachowania](modules/08_reinforcement_learning/04_reward_shaping/README.pl.md) | opcjonalna | 8.2 | gotowa |

## M9 · Współczesna AI i odpowiedzialność

| ID | Lekcja | Rodzaj | Wymaga | Status |
|---|---|---|---|---|
| 9.1 | [Modele generatywne i językowe](modules/09_modern_ai/01_language_models/README.pl.md) | core | 6.3, 7.3 | gotowa |
| 9.2 | [Ograniczenia i odpowiedzialność](modules/09_modern_ai/02_limits_and_responsibility/README.pl.md) | core | 9.1 | gotowa |
| 9.3 | [Tokenizacja](modules/09_modern_ai/03_tokenization/README.pl.md) | opcjonalna | 9.2 | gotowa |
| 9.4 | [Ocena odpowiedzi systemów AI](modules/09_modern_ai/04_evaluating_ai_answers/README.pl.md) | opcjonalna | 9.2 | gotowa |
