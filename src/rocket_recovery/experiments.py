"""Planowane eksperymenty obliczeniowe i generowanie wykresów."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # zapis wykresów do plików bez otwierania okien graficznych

import matplotlib.pyplot as plt

from rocket_recovery.config import GRID_SPECS, Solution, TabuConfig
from rocket_recovery.penalty import EvaluationResult, evaluate_solution
from rocket_recovery.tabu import TabuResult, random_search, tabu_search

DEFAULT_START = Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)

RESULTS_DIR = Path("results")


def _format_solution(solution: Solution) -> str:
    return (
        f"sd={solution.sd:.2f}, sm={solution.sm:.1f}, "
        f"hm={solution.hm:.0f}, td={solution.td:.1f}"
    )


def _best_so_far(history: list[EvaluationResult]) -> list[float]:
    """Krzywa najlepszego dotychczasowego F(x) w kolejności wykonanych symulacji."""
    curve: list[float] = []
    best = float("inf")
    for evaluation in history:
        best = min(best, evaluation.objective)
        curve.append(best)
    return curve


def _print_result(label: str, result: TabuResult) -> None:
    """Wypisuje jeden wiersz tabeli wyników pojedynczego przebiegu."""
    evaluation = result.best_evaluation
    status = "dopuszczalne" if evaluation.feasible else "NIEDOPUSZCZALNE"
    print(
        f"  {label}: F={evaluation.objective:9.2f}  T={evaluation.descent_time:8.2f}  "
        f"kara={evaluation.penalty:8.2f}  [{status}]  iteracje={result.iterations}  "
        f"symulacje={result.evaluations_count}  "
        f"x*=({_format_solution(result.best_solution)})"
    )


def _save_figure(fig: matplotlib.figure.Figure, filename: str) -> Path:
    """Zapisuje wykres do katalogu wynikowego i zwraca ścieżkę pliku."""
    RESULTS_DIR.mkdir(exist_ok=True)
    path = RESULTS_DIR / filename
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    print(f"  wykres zapisany: {path}")
    return path


def run_tenure_experiment(
    tenures: tuple[int, ...] = (3, 5, 7, 10),
    initial_solution: Solution = DEFAULT_START,
    config: TabuConfig | None = None,
) -> None:
    """Bada wpływ długości listy tabu L na zbieżność i wynik."""
    base = config if config is not None else TabuConfig()

    print(f"Eksperyment 1: kadencja L (start x0=({_format_solution(initial_solution)}))")
    histories: dict[str, list[EvaluationResult]] = {}
    for tenure in tenures:
        result = tabu_search(initial_solution, replace(base, tenure=tenure))
        _print_result(f"L={tenure:<2}", result)
        histories[f"L={tenure}"] = result.history

    fig, ax = plt.subplots(figsize=(8, 5))
    for label, history in histories.items():
        ax.plot(_best_so_far(history), label=label)
    ax.set_xlabel("numer symulacji")
    ax.set_ylabel("najlepsze F(x)")
    ax.set_title("Zbieżność Tabu Search dla różnych kadencji L")
    ax.legend()
    _save_figure(fig, "tenure_convergence.png")


def run_neighborhood_experiment(
    initial_solution: Solution = DEFAULT_START,
    config: TabuConfig | None = None,
) -> None:
    """Porównuje warianty ruchów: +/-1 kontra +/-1 i +/-5."""
    base = config if config is not None else TabuConfig()

    print(f"Eksperyment 2: sąsiedztwo ruchów (start x0=({_format_solution(initial_solution)}))")
    variants: dict[str, TabuConfig] = {
        "+/-1": replace(base, step_multipliers=(1,)),
        "+/-1 i +/-5": replace(base, step_multipliers=(1, 5)),
    }
    histories: dict[str, list[EvaluationResult]] = {}
    for label, variant in variants.items():
        result = tabu_search(initial_solution, variant)
        _print_result(f"{label:<12}", result)
        histories[label] = result.history

    fig, ax = plt.subplots(figsize=(8, 5))
    for label, history in histories.items():
        ax.plot(_best_so_far(history), label=label)
    ax.set_xlabel("numer symulacji")
    ax.set_ylabel("najlepsze F(x)")
    ax.set_title("Zbieżność Tabu Search dla różnych sąsiedztw ruchów")
    ax.legend()
    _save_figure(fig, "neighborhood_convergence.png")


def run_penalty_and_starts_experiment(
    penalty_weights: tuple[float, ...] = (500.0, 1000.0, 2000.0),
    starts: list[Solution] | None = None,
    config: TabuConfig | None = None,
) -> None:
    """Bada wrażliwość na wagę kary W oraz wybór punktu startowego x0."""
    base = config if config is not None else TabuConfig()
    if starts is None:
        starts = [
            DEFAULT_START,
            Solution(sd=0.30, sm=4.0, hm=150.0, td=0.0),  # minimalny róg siatki
            Solution(sd=2.50, sm=16.0, hm=450.0, td=10.0),  # maksymalny róg siatki
        ]

    print("Eksperyment 3: waga kary W i punkt startowy x0")
    reference: dict[str, list[EvaluationResult]] = {}
    for weight in penalty_weights:
        for start in starts:
            result = tabu_search(start, replace(base, penalty_weight=weight))
            _print_result(f"W={weight:5.0f} x0=({_format_solution(start)})", result)
            if start == DEFAULT_START:
                reference[f"W={weight:.0f}"] = result.history

    fig, ax = plt.subplots(figsize=(8, 5))
    for label, history in reference.items():
        ax.plot(_best_so_far(history), label=label)
    ax.set_xlabel("numer symulacji")
    ax.set_ylabel("najlepsze F(x)")
    ax.set_title(
        f"Zbieżność dla różnych wag kary W (x0={_format_solution(DEFAULT_START)})"
    )
    ax.legend()
    _save_figure(fig, "penalty_weights_convergence.png")


def run_baseline_comparison(
    config: TabuConfig | None = None,
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Porównuje Tabu Search z losowym przeszukiwaniem przy tej samej liczbie symulacji."""
    cfg = config if config is not None else TabuConfig()

    print(f"Eksperyment 4: Tabu Search vs Random Search (start x0=({_format_solution(initial_solution)}))")
    tabu_result = tabu_search(initial_solution, cfg)
    _print_result("Tabu Search  ", tabu_result)

    random_result = random_search(
        tabu_result.evaluations_count,
        seed=42,
        penalty_weight=cfg.penalty_weight,
    )
    _print_result("Random Search", random_result)
    print(
        f"  (oba algorytmy mają ten sam budżet: {tabu_result.evaluations_count} symulacji)"
    )

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(_best_so_far(tabu_result.history), label="Tabu Search")
    ax.plot(_best_so_far(random_result.history), label="Random Search")
    ax.set_xlabel("numer symulacji")
    ax.set_ylabel("najlepsze F(x)")
    ax.set_title("Tabu Search vs Random Search (równy budżet symulacji)")
    ax.legend()
    _save_figure(fig, "baseline_comparison.png")


def analyze_drogue_delay(
    config: TabuConfig | None = None,
    initial_solution: Solution = DEFAULT_START,
) -> None:
    """Analizuje wpływ opóźnienia otwarcia pilota td na optymalny czas opadania.

    Najpierw Tabu Search znajduje najlepsze sd, sm i hm (przy td z punktu
    startowego), a następnie td jest przesuwana po całej siatce 0--10 s przy
    pozostałych zmiennych ustalonych. Tak widoczny jest wpływ opóźnienia
    otwarcia pilota na czas opadania i dopuszczalność rozwiązania.
    """
    cfg = config if config is not None else TabuConfig()

    print(f"Eksperyment 5: wpływ opóźnienia td (start x0=({_format_solution(initial_solution)}))")
    reference = tabu_search(initial_solution, cfg)
    _print_result("odniesienie TS", reference)

    spec = GRID_SPECS["td"]
    delays: list[float] = []
    times: list[float] = []
    objectives: list[float] = []
    for index in range(spec.num_values):
        td = round(spec.min_value + index * spec.step, 10)
        evaluation = evaluate_solution(
            replace(reference.best_solution, td=td),
            penalty_weight=cfg.penalty_weight,
        )
        delays.append(td)
        times.append(evaluation.descent_time)
        objectives.append(evaluation.objective)
        status = "dopuszczalne" if evaluation.feasible else "NIEDOPUSZCZALNE"
        print(
            f"  td={td:4.1f} s: T={evaluation.descent_time:8.2f}  "
            f"kara={evaluation.penalty:8.2f}  F={evaluation.objective:9.2f}  [{status}]"
        )

    best_index = min(range(len(delays)), key=lambda i: objectives[i])
    print(
        f"  najlepsze td={delays[best_index]:.1f} s "
        f"(T={times[best_index]:.2f} s, F={objectives[best_index]:.2f})"
    )

    fig, (ax_time, ax_objective) = plt.subplots(1, 2, figsize=(12, 5))
    ax_time.plot(delays, times, marker="o")
    ax_time.set_xlabel("opóźnienie pilota td [s]")
    ax_time.set_ylabel("czas opadania T [s]")
    ax_time.set_title("Czas opadania w funkcji td")
    ax_objective.plot(delays, objectives, marker="o")
    ax_objective.set_xlabel("opóźnienie pilota td [s]")
    ax_objective.set_ylabel("F(x) [s]")
    ax_objective.set_title("Funkcja celu w funkcji td")
    fig.tight_layout()
    _save_figure(fig, "drogue_delay.png")


def main() -> None:
    """Punkt wejścia do uruchomienia zestawu eksperymentów."""
    print("=" * 78)
    print("Eksperymenty obliczeniowe: Tabu Search dla układu odzysku FAR-OUT")
    print("=" * 78)
    RESULTS_DIR.mkdir(exist_ok=True)
    print(f"Wykresy zapisywane w katalogu: {RESULTS_DIR.resolve()}\n")

    run_tenure_experiment()
    print()
    run_neighborhood_experiment()
    print()
    run_penalty_and_starts_experiment()
    print()
    run_baseline_comparison()
    print()
    analyze_drogue_delay()

    print("\nWszystkie eksperymenty zakończone.")


if __name__ == "__main__":
    main()
