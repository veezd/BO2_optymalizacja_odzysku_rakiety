"""Planowane eksperymenty obliczeniowe i generowanie wykresów."""

from rocket_recovery.config import Solution, TabuConfig


DEFAULT_START = Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)


def run_tenure_experiment(
    tenures: tuple[int, ...] = (3, 5, 7, 10),
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Bada wpływ długości listy tabu L na zbieżność i wynik."""
    raise NotImplementedError("TODO: zaimplementować eksperyment dla kadencji L")


def run_neighborhood_experiment(
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Porównuje warianty ruchów: +/-1 kontra +/-1 i +/-5."""
    raise NotImplementedError("TODO: zaimplementować porównanie sąsiedztw")


def run_penalty_and_starts_experiment(
    penalty_weights: tuple[float, ...] = (500.0, 1000.0, 2000.0),
    starts: list[Solution] | None = None,
) -> None:
    """Bada wrażliwość na wagę kary W oraz wybór punktu startowego x0."""
    raise NotImplementedError("TODO: zaimplementować eksperyment z wagą kary i punktami startowymi")


def run_baseline_comparison(
    config: TabuConfig | None = None,
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Porównuje Tabu Search z losowym przeszukiwaniem przy tej samej liczbie symulacji."""
    raise NotImplementedError("TODO: zaimplementować porównanie Tabu Search vs Random Search")


def analyze_drogue_delay(
    config: TabuConfig | None = None,
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Analizuje wpływ opóźnienia otwarcia pilota td na optymalny czas opadania."""
    raise NotImplementedError("TODO: zaimplementować analizę zmiennej td")


def main() -> None:
    """Punkt wejścia do uruchomienia zestawu eksperymentów."""
    raise NotImplementedError("TODO: uruchomić zaplanowane eksperymenty po implementacji modułów")


if __name__ == "__main__":
    main()
