"""Symulacja opadania rakiety i model atmosfery ISA."""

from dataclasses import dataclass

from rocket_recovery.config import RocketParams, Solution

# Stałe atmosfery wzorcowej ISA (troposfera, 0–11 km)
ISA_T0 = 288.15        # temperatura na poziomie morza [K]
ISA_RHO0 = 1.225       # gęstość na poziomie morza [kg/m^3]
ISA_LAPSE = 0.0065     # spadek temperatury z wysokością [K/m]
ISA_R = 287.05         # stała gazowa powietrza [J/(kg*K)]
ISA_G = 9.80665        # przyspieszenie ziemskie [m/s^2]
ISA_TROPOPAUSE = 11000.0  # górna granica troposfery [m]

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
    h = altitude

    if h < 0.0:
        h = 0.0
    if h > ISA_TROPOPAUSE:
        h = ISA_TROPOPAUSE

    temperatura=ISA_T0-ISA_LAPSE*h
    exp=ISA_G/(ISA_R*ISA_LAPSE)-1

    return ISA_RHO0*(temperatura/ISA_T0)**exp
        

def effective_drag_area(
    t: float,
    altitude: float,
    solution: Solution,
    params: RocketParams,
    main_open_time: float | None = None,
) -> float:
    """Oblicza chwilową powierzchnię oporową S(t) z uwzględnieniem liniowego napełniania czasz."""
    
    #drogue otwierany w td
    s_drogue = 0.0
    if t >= solution.td:
        napelnienie = (t - solution.td) / params.drogue_inflation_time
        s_drogue = solution.sd * min(1.0, napelnienie)
    
    #main otwierany gdy h<=hm
    s_main = 0.0
    if main_open_time is not None:
        napelnienie = (t - main_open_time) / params.main_inflation_time
        s_main = solution.sm * min(1.0, napelnienie)

    return s_main + s_drogue


def simulate_descent(
    solution: Solution,
    params: RocketParams | None = None,
) -> SimulationResult:
    """Symuluje opadanie metodą Eulera (dt = 0.01 s) od apogeum do ziemi."""
    if params is None:
        params = RocketParams()
    t = 0.0
    h = params.apogee
    v = 0.0

    main_open_time = None
    peak_force = 0.0
    drogue_velocity = None
    drogue_altitude = None 

    max_time = 2000.0  

    
    while h > 0.0 and t < max_time:
        #zapamietanie wysokości otwarcia drogue
        if drogue_altitude is None and t >= solution.td - 1e-9:
            drogue_altitude = h

        #zapamietanie wysokości otwarcia main
        if main_open_time is None and h <= solution.hm:
            main_open_time = t
            drogue_velocity = v

        #siła oporu
        rho = isa_density(h)
        s = effective_drag_area(t, h, solution, params, main_open_time)
        force = 0.5 * rho * v ** 2 * s
        peak_force = max(peak_force, force)

        #krok eulera
        a = params.gravity - force / params.mass
        v += a * params.dt
        h -= v * params.dt
        t += params.dt

    return SimulationResult(
        descent_time=t,
        landing_velocity=v,
        peak_force=peak_force,
        drogue_velocity=drogue_velocity,
        drogue_altitude=drogue_altitude
    )