"""Ograniczenia problemu i funkcja kary F(x) = T(x) + kara(x)."""

from dataclasses import dataclass

from rocket_recovery.config import ConstraintLimits, RocketParams, Solution
from rocket_recovery.model import SimulationResult, simulate_descent


@dataclass(frozen=True)
class EvaluationResult:
    """Pełna ocena rozwiązania: czas opadania, kara oraz wartość funkcji celu."""

    objective: float
    descent_time: float
    penalty: float
    feasible: bool
    sim_result: SimulationResult


def _over(value: float, limit: float) -> float:
    """Względne przekroczenie ograniczenia górnego (0.0, gdy limit dotrzymany)."""
    return max(0.0, (value - limit) / limit)


def _under(value: float, limit: float) -> float:
    """Względne naruszenie ograniczenia dolnego (0.0, gdy limit dotrzymany)."""
    return max(0.0, (limit - value) / limit)


def compute_penalty(
    sim_result: SimulationResult,
    solution: Solution,
    limits: ConstraintLimits,
    weight: float = 1000.0,
) -> float:
    """Oblicza karę za naruszenia ograniczeń (domyślnie +10 s za 1% przekroczenia).

    Pięć grup ograniczeń:
      1. prędkość lądowania <= max_landing_velocity,
      2. szczytowa siła w linach <= max_cord_force,
      3. prędkość pod pilotem >= min_drogue_velocity,
      4. prędkość pod pilotem <= max_drogue_velocity,
      5. wysokość otwarcia głównego hm <= max_main_altitude.

    Kara za jedno ograniczenie to waga pomnożona przez względne naruszenie
    wartości, więc przy domyślnej wadze W = 1000 każde 1% przekroczenia
    limitu dodaje 10 s do funkcji celu F(x) = T(x) + kara(x).
    """
    # Jeśli główny spadochron nigdy się nie otworzył, prędkość pod pilotem jest
    # nieznana; przyjmujemy wartość 0, czyli maksymalne naruszenie dolnego limitu.
    drogue_velocity = sim_result.drogue_velocity
    if drogue_velocity is None:
        drogue_velocity = 0.0

    relative_violation = 0.0
    relative_violation += _over(sim_result.landing_velocity, limits.max_landing_velocity)
    relative_violation += _over(sim_result.peak_force, limits.max_cord_force)
    relative_violation += _under(drogue_velocity, limits.min_drogue_velocity)
    relative_violation += _over(drogue_velocity, limits.max_drogue_velocity)
    relative_violation += _over(solution.hm, limits.max_main_altitude)

    penalty = weight * relative_violation

    # Symulacja nie zakończyła lotu w limicie czasu (brak przyziemienia) --
    # takie rozwiązanie jest z definicji niedopuszczalne i silnie karane.
    if sim_result.descent_time >= 1999.0:
        penalty += 10.0 * weight

    return penalty


def evaluate_solution(
    solution: Solution,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
    penalty_weight: float = 1000.0,
) -> EvaluationResult:
    """Uruchamia symulację i zwraca ocenę F(x) = T(x) + kara(x)."""
    if limits is None:
        limits = ConstraintLimits()

    sim_result = simulate_descent(solution, params)
    penalty = compute_penalty(sim_result, solution, limits, penalty_weight)

    return EvaluationResult(
        objective=sim_result.descent_time + penalty,
        descent_time=sim_result.descent_time,
        penalty=penalty,
        feasible=penalty <= 0.0,
        sim_result=sim_result,
    )
