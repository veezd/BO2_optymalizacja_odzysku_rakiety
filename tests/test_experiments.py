"""Testy dymne eksperymentów obliczeniowych (mikro-budżety symulacji)."""

import os
import tempfile
import unittest
from pathlib import Path

from rocket_recovery import config, experiments

SMALL_CONFIG = config.TabuConfig(
    tenure=2, step_multipliers=(1,), max_iter=2, max_no_improve=2
)
START = config.Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)


class TestExperiments(unittest.TestCase):
    def setUp(self) -> None:
        self._cwd = os.getcwd()
        self._tmp = tempfile.TemporaryDirectory()
        os.chdir(self._tmp.name)
        self.addCleanup(self._cleanup)

    def _cleanup(self) -> None:
        os.chdir(self._cwd)
        self._tmp.cleanup()

    def test_tenure_experiment_saves_figure(self) -> None:
        experiments.run_tenure_experiment(tenures=(3,), initial_solution=START, config=SMALL_CONFIG)
        self.assertTrue((Path("results") / "tenure_convergence.png").exists())

    def test_neighborhood_experiment_saves_figure(self) -> None:
        experiments.run_neighborhood_experiment(initial_solution=START, config=SMALL_CONFIG)
        self.assertTrue((Path("results") / "neighborhood_convergence.png").exists())

    def test_penalty_and_starts_experiment_saves_figure(self) -> None:
        experiments.run_penalty_and_starts_experiment(
            penalty_weights=(1000.0,), starts=[START], config=SMALL_CONFIG
        )
        self.assertTrue((Path("results") / "penalty_weights_convergence.png").exists())

    def test_baseline_comparison_saves_figure(self) -> None:
        experiments.run_baseline_comparison(config=SMALL_CONFIG, initial_solution=START)
        self.assertTrue((Path("results") / "baseline_comparison.png").exists())

    def test_drogue_delay_analysis_saves_figure(self) -> None:
        experiments.analyze_drogue_delay(config=SMALL_CONFIG, initial_solution=START)
        self.assertTrue((Path("results") / "drogue_delay.png").exists())


if __name__ == "__main__":
    unittest.main()
