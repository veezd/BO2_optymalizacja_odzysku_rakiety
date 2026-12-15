# Jak korzystać z aplikacji

Ten projekt dobiera parametry układu odzysku rakiety FAR-OUT (powierzchnie spadochronów, wysokość i moment ich otwarcia) algorytmem **Tabu Search**. Cel: rakieta opada jak najkrócej i spełnia wymagania EuRoC.

## 1. Instalacja (raz)

Wymagany Python 3.11+. W katalogu projektu wykonaj:

```bash
pip install -e .
```

To instaluje pakiet wraz z zależnościami (numpy, matplotlib) i komendą `rocket-experiments`.

Nie chcesz nic instalować? Pomiń ten krok i dodawaj `PYTHONPATH=src` przed każdą komendą — przykłady poniżej.

## 2. Pojedyncza optymalizacja

```bash
python -m rocket_recovery.main
# bez instalacji:
PYTHONPATH=src python3 -m rocket_recovery.main
```

Program uruchamia jeden przebieg Tabu Search z domyślnego punktu startowego i wypisuje:

- najlepsze znalezione rozwiązanie x*,
- czas opadania T, karę i funkcję celu F = T + kara,
- tabelę zgodności z ograniczeniami EuRoC (prędkość lądowania, siła w linach, prędkość pod pilotem, wysokość otwarcia głównego).

Trwa kilka sekund.

## 3. Pełny zestaw eksperymentów

```bash
rocket-experiments
# bez instalacji:
PYTHONPATH=src python3 -m rocket_recovery.experiments
```

Wykonywanych jest 5 eksperymentów (kadencja listy tabu, rodzaj sąsiedztwa, waga kary i punkty startowe, porównanie z przeszukiwaniem losowym, wpływ opóźnienia pilota). Wyniki to:

- **tabele na ekranie** — po jednym wierszu na każdy przebieg,
- **wykresy PNG** w katalogu `results/`.

Całość trwa około 3 minut.

## 4. Testy

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
```

Powinno pojawić się `OK`.

## Co oznaczają symbole

| Symbol | Znaczenie |
|--------|-----------|
| `sd` | powierzchnia oporowa spadochronu pilota |
| `sm` | powierzchnia oporowa spadochronu głównego |
| `hm` | wysokość otwarcia spadochronu głównego |
| `td` | opóźnienie otwarcia pilota po apogeum |
| `T` | czas opadania — to minimalizujemy |
| `kara` | „sztuczne" sekundy za naruszenie ograniczeń |
| `F = T + kara` | funkcja celu algorytmu |
| `dopuszczalne` | wszystkie ograniczenia spełnione (kara = 0) |

## Jak zmienić ustawienia

Wszystkie parametry (kadencja, kroki ruchów, limit iteracji, waga kary, ograniczenia EuRoC) siedzą w jednym pliku: `src/rocket_recovery/config.py`. Zmieniasz wartość, zapisujesz i uruchamiasz ponownie.
