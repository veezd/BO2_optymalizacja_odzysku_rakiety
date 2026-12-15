"""Testy funkcji kary i oceny rozwiązań."""

import unittest

from rocket_recovery import config, model, penalty


class TestComputePenalty(unittest.TestCase):
    def setUp(self) -> None:
        self.limits = config.ConstraintLimits()
        self.solution = config.Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)

    def _sim(self, **overrides) -> model.SimulationResult:
        values = dict(
            descent_time=120.0,
            landing_velocity=5.0,
            peak_force=2000.0,
            drogue_velocity=30.0,
            drogue_altitude=400.0,
        )
        values.update(overrides)
        return model.SimulationResult(**values)

    def test_feasible_result_has_zero_penalty(self) -> None:
        self.assertEqual(
            penalty.compute_penalty(self._sim(), self.solution, self.limits), 0.0
        )

    def test_landing_velocity_violation_scales_with_weight(self) -> None:
        sim = self._sim(landing_velocity=9.9)  # 10% ponad limit 9 m/s
        self.assertAlmostEqual(
            penalty.compute_penalty(sim, self.solution, self.limits, weight=1000.0),
            100.0,
        )
        self.assertAlmostEqual(
            penalty.compute_penalty(sim, self.solution, self.limits, weight=500.0),
            50.0,
        )

    def test_cord_force_violation(self) -> None:
        sim = self._sim(peak_force=8250.0)  # 10% ponad limit 7500 N
        self.assertAlmostEqual(
            penalty.compute_penalty(sim, self.solution, self.limits), 100.0
        )

    def test_drogue_velocity_lower_and_upper_bound(self) -> None:
        slow = self._sim(drogue_velocity=20.0)  # 3 m/s poniżej minimum 23 m/s
        self.assertAlmostEqual(
            penalty.compute_penalty(slow, self.solution, self.limits),
            1000.0 * 3.0 / 23.0,
        )
        fast = self._sim(drogue_velocity=46.0)  # dokładnie na górnym limicie
        self.assertEqual(
            penalty.compute_penalty(fast, self.solution, self.limits), 0.0
        )
        faster = self._sim(drogue_velocity=50.0)  # 4 m/s ponad maksimum 46 m/s
        self.assertAlmostEqual(
            penalty.compute_penalty(faster, self.solution, self.limits),
            1000.0 * 4.0 / 46.0,
        )

    def test_missing_drogue_velocity_is_worst_case(self) -> None:
        sim = self._sim(drogue_velocity=None)
        self.assertAlmostEqual(
            penalty.compute_penalty(sim, self.solution, self.limits), 1000.0
        )

    def test_main_altitude_violation(self) -> None:
        solution = config.Solution(sd=1.20, sm=12.8, hm=460.0, td=0.0)
        self.assertAlmostEqual(
            penalty.compute_penalty(self._sim(), solution, self.limits),
            1000.0 * 10.0 / 450.0,
        )

    def test_timed_out_simulation_is_heavily_penalised(self) -> None:
        sim = self._sim(descent_time=1999.5)
        self.assertAlmostEqual(
            penalty.compute_penalty(sim, self.solution, self.limits), 10_000.0
        )


class TestEvaluateSolution(unittest.TestCase):
    def test_evaluate_solution_of_default_start(self) -> None:
        solution = config.Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)
        evaluation = penalty.evaluate_solution(solution)

        self.assertIsInstance(evaluation, penalty.EvaluationResult)
        self.assertIsInstance(evaluation.sim_result, model.SimulationResult)
        self.assertGreater(evaluation.descent_time, 0.0)
        self.assertAlmostEqual(
            evaluation.objective, evaluation.descent_time + evaluation.penalty
        )
        self.assertEqual(evaluation.feasible, evaluation.penalty == 0.0)
        self.assertGreaterEqual(evaluation.penalty, 0.0)


if __name__ == "__main__":
    unittest.main()
