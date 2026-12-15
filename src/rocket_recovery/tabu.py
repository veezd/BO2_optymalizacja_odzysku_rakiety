"""Algorytm Tabu Search: generowanie sąsiedztwa, lista tabu i kryterium aspiracji."""

import random
from dataclasses import dataclass, replace

from rocket_recovery.config import (
    GRID_SPECS,
    ConstraintLimits,
    RocketParams,
    Solution,
    TabuConfig,
    VariableSpec,
)
from rocket_recovery.penalty import EvaluationResult, evaluate_solution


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


def _grid_index(spec: VariableSpec, value: float) -> int:
    """Indeks najbliższego węzła siatki dla danej wartości zmiennej."""
    return round((value - spec.min_value) / spec.step)


def _grid_value(spec: VariableSpec, index: int) -> float:
    """Wartość siatki dla indeksu (zaokrąglona, by usuwać błędy zmiennoprzecinkowe)."""
    return round(spec.min_value + index * spec.step, 10)


def generate_neighbors(
    solution: Solution,
    step_multipliers: tuple[int, ...] = (1, 5),
) -> list[tuple[Move, Solution]]:
    """Generuje sąsiedztwo N(x) przez zmianę jednej zmiennej o +/- kroki w granicach siatki.

    Dla każdej z czterech zmiennych i każdego mnożnika k ze step_multipliers
    tworzony jest sąsiad o k węzłów siatki w górę i w dół (o ile mieści się
    w granicach [min_value, max_value]). Dla domyślnych kroków (1, 5) daje to
    co najwyżej 4 * 2 * 2 = 16 sąsiadów.
    """
    neighbors: list[tuple[Move, Solution]] = []

    for name, spec in GRID_SPECS.items():
        base_index = _grid_index(spec, getattr(solution, name))
        for steps in step_multipliers:
            if steps <= 0:
                continue
            for direction in (1, -1):
                index = base_index + direction * steps
                if 0 <= index < spec.num_values:
                    move = Move(variable=name, steps=direction * steps)
                    candidate = replace(solution, **{name: _grid_value(spec, index)})
                    neighbors.append((move, candidate))

    return neighbors


def tabu_search(
    initial_solution: Solution,
    config: TabuConfig | None = None,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
) -> TabuResult:
    """Wykonuje przeszukiwanie Tabu Search z pamięcią kierunku ruchu i aspiracją.

    W każdej iteracji oceniani są wszyscy sąsiedzi bieżącego rozwiązania
    (sąsiedztwo N(x)) i wybierany jest najlepszy dopuszczalny ruch. Po ruchu
    po zmiennej x_i w kierunku d ruch powrotny (x_i, -d) trafia na listę tabu
    na `tenure` iteracji -- to jest pamięć kierunku ruchu. Ruch tabu można
    jednak wykonać, jeśli spełnia kryterium aspiracji, czyli prowadzi do
    lepszego wyniku niż dotychczasowe najlepsze F(x). Pętla kończy się po
    `max_iter` iteracjach albo po `max_no_improve` iteracjach bez poprawy
    najlepszego wyniku.

    `history` zawiera oceny wszystkich przebadanych rozwiązań w kolejności
    obliczeń (zaczynając od punktu startowego), więc długość historii jest
    równa liczbie wykonanych symulacji `evaluations_count`.
    """
    if config is None:
        config = TabuConfig()

    history: list[EvaluationResult] = []

    def evaluate(candidate: Solution) -> EvaluationResult:
        evaluation = evaluate_solution(candidate, params, limits, config.penalty_weight)
        history.append(evaluation)
        return evaluation

    current = initial_solution
    current_evaluation = evaluate(current)
    best = current
    best_evaluation = current_evaluation

    tabu_until: dict[tuple[str, int], int] = {}
    iterations = 0
    iterations_without_improvement = 0

    for iteration in range(1, config.max_iter + 1):
        iterations = iteration
        candidates = generate_neighbors(current, config.step_multipliers)
        if not candidates:
            break

        best_admissible: tuple[Move, Solution, EvaluationResult] | None = None
        best_tabu: tuple[Move, Solution, EvaluationResult] | None = None

        for move, candidate in candidates:
            evaluation = evaluate(candidate)
            entry = (move, candidate, evaluation)

            if best_tabu is None or evaluation.objective < best_tabu[2].objective:
                best_tabu = entry

            is_tabu = tabu_until.get((move.variable, move.direction), 0) > iteration
            aspirates = evaluation.objective < best_evaluation.objective
            if not is_tabu or aspirates:
                if (
                    best_admissible is None
                    or evaluation.objective < best_admissible[2].objective
                ):
                    best_admissible = entry

        # Gdyby wszyscy sąsiedzi byli tabu i nikt nie spełniał aspiracji,
        # wykonujemy najlepszy ruch tabu ("least bad"), by nie zablokować
        # przeszukiwania.
        chosen = best_admissible if best_admissible is not None else best_tabu
        move, current, current_evaluation = chosen

        # Ruch powrotny po tej samej zmiennej jest tabu przez `tenure` iteracji.
        tabu_until[move.reverse_key] = iteration + config.tenure

        if current_evaluation.objective < best_evaluation.objective:
            best = current
            best_evaluation = current_evaluation
            iterations_without_improvement = 0
        else:
            iterations_without_improvement += 1

        if iterations_without_improvement >= config.max_no_improve:
            break

    return TabuResult(
        best_solution=best,
        best_evaluation=best_evaluation,
        history=history,
        iterations=iterations,
        evaluations_count=len(history),
    )


def random_search(
    n_evaluations: int,
    seed: int | None = None,
    params: RocketParams | None = None,
    limits: ConstraintLimits | None = None,
    penalty_weight: float = 1000.0,
) -> TabuResult:
    """Losowe przeszukiwanie przestrzeni rozwiązań jako punkt odniesienia.

    Generuje `n_evaluations` losowych rozwiązań (każda zmienna losowana ze
    węzłów swojej siatki) i zwraca najlepszy znaleziony wynik. Historia
    zawiera oceny wszystkich wylosowanych rozwiązań w kolejności losowania.
    """
    if n_evaluations < 1:
        raise ValueError("n_evaluations musi być liczbą dodatnią")

    rng = random.Random(seed)
    history: list[EvaluationResult] = []
    best: Solution | None = None
    best_evaluation: EvaluationResult | None = None

    for _ in range(n_evaluations):
        values = {
            name: _grid_value(spec, rng.randrange(spec.num_values))
            for name, spec in GRID_SPECS.items()
        }
        candidate = Solution(**values)
        evaluation = evaluate_solution(candidate, params, limits, penalty_weight)
        history.append(evaluation)
        if best_evaluation is None or evaluation.objective < best_evaluation.objective:
            best = candidate
            best_evaluation = evaluation

    assert best is not None and best_evaluation is not None
    return TabuResult(
        best_solution=best,
        best_evaluation=best_evaluation,
        history=history,
        iterations=n_evaluations,
        evaluations_count=len(history),
    )
