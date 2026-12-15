"""Testy algorytmu Tabu Search: sąsiedztwo, lista tabu, przeszukiwanie losowe."""

import unittest

from rocket_recovery import config, penalty, tabu

DEFAULT_START = config.Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)
SMALL_CONFIG = config.TabuConfig(
    tenure=3, step_multipliers=(1,), max_iter=5, max_no_improve=5
)


class TestGenerateNeighbors(unittest.TestCase):
    def test_default_start_has_twelve_neighbors(self) -> None:
        # sd i sm mają pełne 4 ruchy; hm i td leżą na krawędziach siatki (po 2).
        neighbors = tabu.generate_neighbors(DEFAULT_START)
        self.assertEqual(len(neighbors), 12)

    def test_corner_solution_has_eight_neighbors(self) -> None:
        corner = config.Solution(sd=0.30, sm=4.0, hm=150.0, td=0.0)
        neighbors = tabu.generate_neighbors(corner)
        self.assertEqual(len(neighbors), 8)
        for _, candidate in neighbors:
            self.assertGreaterEqual(candidate.sd, 0.30)
            self.assertGreaterEqual(candidate.sm, 4.0)
            self.assertGreaterEqual(candidate.hm, 150.0)
            self.assertGreaterEqual(candidate.td, 0.0)

    def test_neighbors_stay_on_grid_and_change_one_variable(self) -> None:
        for move, candidate in tabu.generate_neighbors(DEFAULT_START, (1, 5)):
            spec = config.GRID_SPECS[move.variable]
            value = getattr(candidate, move.variable)
            self.assertGreaterEqual(value, spec.min_value)
            self.assertLessEqual(value, spec.max_value)
            index = round((value - spec.min_value) / spec.step)
            nearest_node = round(spec.min_value + index * spec.step, 10)
            self.assertAlmostEqual(value, nearest_node, places=9)

            changed = [
                name
                for name in ("sd", "sm", "hm", "td")
                if getattr(candidate, name) != getattr(DEFAULT_START, name)
            ]
            self.assertEqual(changed, [move.variable])
            expected_direction = 1 if value > getattr(DEFAULT_START, move.variable) else -1
            self.assertEqual(move.direction, expected_direction)

    def test_no_duplicates_in_neighborhood(self) -> None:
        solutions = [candidate for _, candidate in tabu.generate_neighbors(DEFAULT_START)]
        self.assertEqual(len(solutions), len(set(solutions)))


class TestTabuSearch(unittest.TestCase):
    def test_small_run_returns_consistent_result(self) -> None:
        result = tabu.tabu_search(DEFAULT_START, SMALL_CONFIG)

        self.assertLessEqual(result.iterations, SMALL_CONFIG.max_iter)
        self.assertEqual(result.evaluations_count, len(result.history))

        start_evaluation = penalty.evaluate_solution(
            DEFAULT_START, penalty_weight=SMALL_CONFIG.penalty_weight
        )
        self.assertAlmostEqual(result.history[0].objective, start_evaluation.objective)
        self.assertLessEqual(
            result.best_evaluation.objective, start_evaluation.objective
        )

    def test_best_solution_lies_on_grid(self) -> None:
        result = tabu.tabu_search(DEFAULT_START, SMALL_CONFIG)
        for name, spec in config.GRID_SPECS.items():
            value = getattr(result.best_solution, name)
            self.assertGreaterEqual(value, spec.min_value)
            self.assertLessEqual(value, spec.max_value)
            index = round((value - spec.min_value) / spec.step)
            nearest_node = round(spec.min_value + index * spec.step, 10)
            self.assertAlmostEqual(value, nearest_node, places=9)


class TestRandomSearch(unittest.TestCase):
    def test_random_search_is_deterministic_for_fixed_seed(self) -> None:
        first = tabu.random_search(5, seed=7)
        second = tabu.random_search(5, seed=7)

        self.assertEqual(first.best_solution, second.best_solution)
        self.assertEqual(len(first.history), 5)
        self.assertEqual(first.evaluations_count, 5)
        self.assertEqual(first.iterations, 5)

    def test_random_search_best_is_best_sampled_solution(self) -> None:
        result = tabu.random_search(5, seed=13)
        best_objective = min(evaluation.objective for evaluation in result.history)
        self.assertAlmostEqual(result.best_evaluation.objective, best_objective)

    def test_random_search_rejects_non_positive_budget(self) -> None:
        with self.assertRaises(ValueError):
            tabu.random_search(0)


if __name__ == "__main__":
    unittest.main()
