"""Ograniczenia problemu i funkcja kary F(x) = T(x) + kara(x)."""

from dataclasses import dataclass

from rocket_recovery.config import ConstraintLimits, RocketParams, Solution
from rocket_recovery.model import SimulationResult


@dataclass(frozen=True)
class EvaluationResult:
    """Pełna ocena rozwiązania: czas opadania, kara oraz wartość funkcji celu."""

    objective: float
    descent_time: float
    penalty: float
    feasible: bool
    sim_result: SimulationResult


def compute_penalty(
    sim_result: SimulationResult,
    solution: Solution,
    limits: ConstraintLimits | None = None,
    weight: float = 1000.0,
) -> float:
    """Oblicza karę za naruszenia ograniczeń (domyślnie +10 s za 1% przekroczenia)."""
    raise NotImplementedError("TODO: zaimplementować karę dla wszystkich pięciu grup ograniczeń")


def evaluate_solution(
    solution: Solution,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
    penalty_weight: float = 1000.0,
) -> EvaluationResult:
    """Uruchamia symulację i zwraca ocenę F(x) = T(x) + kara(x)."""
    raise NotImplementedError("TODO: połączyć simulate_descent i compute_penalty")
