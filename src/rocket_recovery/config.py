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
    def num_values(self) -> int: # useless? nie widze narazie zastosowan dla tej metody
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

    sd: float # powierzchnia oporowa pilota Cd*Ad
    sm: float # powierzchnia oporowa glownego Cm*Am
    hm: float # wysokosc otwarcia spadochronu glownego
    td: float # opoznienie otwarcia pilota po apogeum


@dataclass(frozen=True)
class RocketParams:
    """Parametry fizyczne rakiety FAR-OUT i ustawienia symulacji."""

    mass: float = 63.6 # masa rakiety xd
    apogee: float = 7000.0 # wysokosc na ktora leci rakieta
    dt: float = 0.01 # najmniejsza probka czasu
    drogue_inflation_time: float = 0.5 # czas otwarcia pilota, zalezny od wielkosci? mozna zastosowac przyblizenie
    main_inflation_time: float = 1.0 # podobnie co wyzej
    gravity: float = 9.80665


@dataclass(frozen=True)
class ConstraintLimits:
    """Ograniczenia lotu wg wymagań EuRoC i wytrzymałości lin."""

    max_landing_velocity: float = 9.0 # max, m/s
    max_cord_force: float = 7500.0 # max, N, wspolczynnik bezpieczenstwa 2, faktyczny max lin 15kN
    min_drogue_velocity: float = 23.0 # m/s
    max_drogue_velocity: float = 46.0 # m/s
    max_main_altitude: float = 450.0 # m. Dla otwarcia glownego spadochronu.


@dataclass(frozen=True)
class TabuConfig:
    """Parametry algorytmu Tabu Search."""

    tenure: int = 7 # kadencja, testowac 3,5,10 w experiments
    step_multipliers: tuple[int, ...] = (1, 5) # kroki, jakie moze wykonywac algorytm
    max_iter: int = 150
    max_no_improve: int = 40 # warunki wyjscia z algorytmu
    penalty_weight: float = 1000.0 # waga kary, do przekminy w trakcie implementacji penalty w jaki sposob to bedzie oddzialywac
