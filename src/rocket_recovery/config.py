"""Parametry problemu, siatka zmiennych decyzyjnych i konfiguracja Tabu Search."""

from dataclasses import dataclass


@dataclass(frozen=True)
class VariableSpec:
    """Specyfikacja dyskretnej zmiennej decyzyjnej na siatce."""

    name: str
    min_value: float
    max_value: float
    step: float

    @property
    def num_values(self) -> int:
        return round((self.max_value - self.min_value) / self.step) + 1


GRID_SPECS: dict[str, VariableSpec] = {
    "sd": VariableSpec(name="sd", min_value=0.30, max_value=2.50, step=0.05),
    "sm": VariableSpec(name="sm", min_value=4.0, max_value=16.0, step=0.2),
    "hm": VariableSpec(name="hm", min_value=150.0, max_value=450.0, step=10.0),
    "td": VariableSpec(name="td", min_value=0.0, max_value=10.0, step=0.5),
}


@dataclass(frozen=True)
class Solution:
    """Wektor zmiennych decyzyjnych x = (Sd, Sm, hm, td)."""

    sd: float
    sm: float
    hm: float
    td: float


@dataclass(frozen=True)
class RocketParams:
    """Parametry fizyczne rakiety FAR-OUT i ustawienia symulacji."""

    mass: float = 63.6
    apogee: float = 7000.0
    dt: float = 0.01
    drogue_inflation_time: float = 0.5
    main_inflation_time: float = 1.0
    gravity: float = 9.80665


@dataclass(frozen=True)
class ConstraintLimits:
    """Ograniczenia lotu wg wymagań EuRoC i wytrzymałości lin."""

    max_landing_velocity: float = 9.0
    max_cord_force: float = 7500.0
    min_drogue_velocity: float = 23.0
    max_drogue_velocity: float = 46.0
    max_main_altitude: float = 450.0


@dataclass(frozen=True)
class TabuConfig:
    """Parametry algorytmu Tabu Search."""

    tenure: int = 7
    step_multipliers: tuple[int, ...] = (1, 5)
    max_iter: int = 150
    max_no_improve: int = 40
    penalty_weight: float = 1000.0
