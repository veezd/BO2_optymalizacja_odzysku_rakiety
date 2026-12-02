"""Testy szkieletu projektu i konfiguracji siatki."""

import unittest

from rocket_recovery import config, experiments, model, penalty, tabu


class TestSkeleton(unittest.TestCase):
    def test_grid_size_matches_specification(self) -> None:
        self.assertEqual(config.GRID_SPECS["sd"].num_values, 45)
        self.assertEqual(config.GRID_SPECS["sm"].num_values, 61)
        self.assertEqual(config.GRID_SPECS["hm"].num_values, 31)
        self.assertEqual(config.GRID_SPECS["td"].num_values, 21)

    def test_move_reverse_key(self) -> None:
        move = tabu.Move(variable="sd", steps=-5)
        self.assertEqual(move.direction, -1)
        self.assertEqual(move.reverse_key, ("sd", 1))

    def test_stubs_raise_not_implemented(self) -> None:
        sol = experiments.DEFAULT_START
        with self.assertRaises(NotImplementedError):
            model.simulate_descent(sol)
        with self.assertRaises(NotImplementedError):
            penalty.evaluate_solution(sol)
        with self.assertRaises(NotImplementedError):
            tabu.tabu_search(sol)


if __name__ == "__main__":
    unittest.main()
