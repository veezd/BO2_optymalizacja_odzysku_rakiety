"""Główna pętla programu: przebieg optymalizacji Tabu Search i raport wyników."""

from rocket_recovery.config import ConstraintLimits, Solution, TabuConfig
from rocket_recovery.penalty import EvaluationResult, evaluate_solution
from rocket_recovery.tabu import TabuResult, tabu_search

DEFAULT_START = Solution(sd=1.20, sm=12.8, hm=450.0, td=0.0)


def _format_solution(solution: Solution) -> str:
    return (
        f"sd={solution.sd:.2f} m2, sm={solution.sm:.1f} m2, "
        f"hm={solution.hm:.0f} m, td={solution.td:.1f} s"
    )


def _constraint_report(
    solution: Solution,
    evaluation: EvaluationResult,
    limits: ConstraintLimits,
) -> list[str]:
    """Wiersze raportu zgodności rozwiązania z ograniczeniami EuRoC."""
    sim = evaluation.sim_result
    drogue = sim.drogue_velocity
    checks = [
        (
            "Prędkość lądowania",
            f"{sim.landing_velocity:.2f} m/s",
            f"<= {limits.max_landing_velocity:.1f} m/s",
            sim.landing_velocity <= limits.max_landing_velocity,
        ),
        (
            "Szczytowa siła w linach",
            f"{sim.peak_force:.0f} N",
            f"<= {limits.max_cord_force:.0f} N",
            sim.peak_force <= limits.max_cord_force,
        ),
        (
            "Prędkość pod pilotem",
            f"{drogue:.2f} m/s" if drogue is not None else "brak",
            f"{limits.min_drogue_velocity:.0f}..{limits.max_drogue_velocity:.0f} m/s",
            drogue is not None
            and limits.min_drogue_velocity <= drogue <= limits.max_drogue_velocity,
        ),
        (
            "Wysokość otwarcia głównego",
            f"{solution.hm:.0f} m",
            f"<= {limits.max_main_altitude:.0f} m",
            solution.hm <= limits.max_main_altitude,
        ),
    ]
    return [
        f"{name:<26} {value:>12}  wymóg: {requirement:<14} [{'OK' if ok else 'NARUSZENIE'}]"
        for name, value, requirement, ok in checks
    ]


def main(config: TabuConfig | None = None, start: Solution | None = None) -> None:
    """Uruchamia główną pętlę programu: optymalizację Tabu Search i raport.

    Argumenty `config` i `start` pozwalają nadpisać domyślną konfigurację
    algorytmu oraz punkt startowy (przydatne w testach). Bez argumentów
    wykonywany jest pojedynczy przebieg z domyślnymi ustawieniami projektu.
    """
    config = config if config is not None else TabuConfig()
    start = start if start is not None else DEFAULT_START
    limits = ConstraintLimits()

    print("=" * 78)
    print("Optymalizacja układu odzysku rakiety FAR-OUT -- Tabu Search")
    print("=" * 78)
    print(f"Punkt startowy x0: {_format_solution(start)}")
    print(
        f"Konfiguracja: kadencja L={config.tenure}, kroki={config.step_multipliers}, "
        f"max_iter={config.max_iter}, max_no_improve={config.max_no_improve}, "
        f"waga kary W={config.penalty_weight:.0f}"
    )

    start_evaluation = evaluate_solution(start, limits=limits)
    print(
        f"\nOcena punktu startowego: T={start_evaluation.descent_time:.2f} s, "
        f"kara={start_evaluation.penalty:.2f}, F={start_evaluation.objective:.2f}"
    )

    print("\nUruchamiam Tabu Search...")
    result: TabuResult = tabu_search(start, config, limits=limits)

    best = result.best_solution
    evaluation = result.best_evaluation
    status = "DOPUSZCZALNE" if evaluation.feasible else "NIEDOPUSZCZALNE"
    print(
        f"\nZakończono po {result.iterations} iteracjach "
        f"({result.evaluations_count} symulacji)."
    )
    print(f"\nNajlepsze rozwiązanie x*: {_format_solution(best)}")
    print(
        f"T(x*)={evaluation.descent_time:.2f} s, kara={evaluation.penalty:.2f}, "
        f"F(x*)={evaluation.objective:.2f} [{status}]"
    )
    print("\nSprawdzenie ograniczeń EuRoC dla x*:")
    for line in _constraint_report(best, evaluation, limits):
        print(f"  {line}")

    print(
        "\nPełny zestaw eksperymentów porównawczych (kadencja, sąsiedztwa, wagi kary,"
        "\npunkt odniesienia, analiza td) uruchomisz komendą: rocket-experiments"
    )


if __name__ == "__main__":
    main()
