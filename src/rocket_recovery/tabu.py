"""Algorytm Tabu Search: generowanie sąsiedztwa, lista tabu i kryterium aspiracji."""

from dataclasses import dataclass

from rocket_recovery.config import ConstraintLimits, RocketParams, Solution, TabuConfig
from rocket_recovery.penalty import EvaluationResult


@dataclass(frozen=True)
class Move:
    """Pojedynczy ruch na siatce zmiennych decyzyjnych."""

    variable: str
    steps: int

    @property
    def direction(self) -> int:
        return 1 if self.steps > 0 else -1

    @property
    def reverse_key(self) -> tuple[str, int]:
        return (self.variable, -self.direction)


@dataclass(frozen=True)
class TabuResult:
    """Wynik działania algorytmu przeszukiwania."""

    best_solution: Solution
    best_evaluation: EvaluationResult
    history: list[EvaluationResult]
    iterations: int
    evaluations_count: int


def generate_neighbors(
    solution: Solution,
    step_multipliers: tuple[int, ...] = (1, 5),
) -> list[tuple[Move, Solution]]:
    """Generuje sąsiedztwo N(x) przez zmianę jednej zmiennej o +/- kroki w granicach siatki."""
    raise NotImplementedError("TODO: zaimplementować generowanie do 16 sąsiadów na siatce")


def tabu_search(
    initial_solution: Solution,
    config: TabuConfig | None = None,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
) -> TabuResult:
    """Wykonuje przeszukiwanie Tabu Search z pamięcią kierunku ruchu i aspiracją."""
    raise NotImplementedError("TODO: zaimplementować główną pętlę Tabu Search")


def random_search(
    n_evaluations: int,
    seed: int | None = None,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
    penalty_weight: float = 1000.0,
) -> TabuResult:
    """Losowe przeszukiwanie przestrzeni rozwiązań jako punkt odniesienia."""
    raise NotImplementedError("TODO: zaimplementować przeszukiwanie losowe przy zadanym budżecie symulacji")
