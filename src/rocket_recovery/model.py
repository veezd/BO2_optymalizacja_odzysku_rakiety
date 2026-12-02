"""Symulacja opadania rakiety i model atmosfery ISA."""

from dataclasses import dataclass

from rocket_recovery.config import RocketParams, Solution


@dataclass(frozen=True)
class SimulationResult:
    """Wyniki pojedynczej symulacji lotu od apogeum do przyziemienia."""

    descent_time: float
    landing_velocity: float
    peak_force: float
    drogue_velocity: float
    drogue_altitude: float


def isa_density(altitude: float) -> float:
    """Zwraca gęstość powietrza rho(h) [kg/m^3] wg standardowej atmosfery ISA."""
    raise NotImplementedError("TODO: zaimplementować model atmosfery wzorcowej ISA")


def effective_drag_area(
    t: float,
    altitude: float,
    solution: Solution,
    params: RocketParams,
    main_open_time: float | None = None,
) -> float:
    """Oblicza chwilową powierzchnię oporową S(t) z uwzględnieniem liniowego napełniania czasz."""
    raise NotImplementedError("TODO: zaimplementować S(t) z opóźnieniem td i napełnianiem pilota/głównego")


def simulate_descent(
    solution: Solution,
    params: RocketParams | None = None,
) -> SimulationResult:
    """Symuluje opadanie metodą Eulera (dt = 0.01 s) od apogeum do ziemi."""
    raise NotImplementedError("TODO: zaimplementować symulację ruchu: m*dv/dt = m*g - 0.5*rho(h)*v^2*S(t)")
