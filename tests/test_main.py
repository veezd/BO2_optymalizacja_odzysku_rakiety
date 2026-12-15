"""Testy głównej pętli programu."""

import io
import unittest
from contextlib import redirect_stdout

from rocket_recovery import config
from rocket_recovery import main as main_module

SMALL_CONFIG = config.TabuConfig(
    tenure=2, step_multipliers=(1,), max_iter=2, max_no_improve=2
)


class TestMain(unittest.TestCase):
    def test_main_prints_report(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            main_module.main(config=SMALL_CONFIG)

        output = buffer.getvalue()
        self.assertIn("Tabu Search", output)
        self.assertIn("Ocena punktu startowego", output)
        self.assertIn("Najlepsze rozwiązanie x*", output)
        self.assertIn("Sprawdzenie ograniczeń EuRoC", output)
        self.assertIn("iteracjach", output)

    def test_main_uses_start_evaluation_in_report(self) -> None:
        buffer = io.StringIO()
        with redirect_stdout(buffer):
            main_module.main(
                config=SMALL_CONFIG,
                start=config.Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0),
            )

        output = buffer.getvalue()
        self.assertIn("sd=1.20", output)
        self.assertIn("T=", output)
        self.assertIn("hm=450", output)


if __name__ == "__main__":
    unittest.main()
