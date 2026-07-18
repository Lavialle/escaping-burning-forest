"""
Ce module permet de tester les performances des différents algorithmes de recherche de chemin.
Il utilise la classe Forest pour gérer la grille et les arbres, et mesure le temps
d'exécution pour chaque algorithme.
"""

import time

from .error_handler import ErrorHandler
from .forest import Forest


def run_benchmark(grid_file: str, num_runs: int = 5) -> None:
    """
    Test les performances des différents algorithmes.
    Args:
        grid_file: Fichier de grille à tester
        num_runs: Nombre d'exécutions pour moyenner les résultats
    """
    # Lecture de la grille
    grid_content = ErrorHandler.read_grid_file(grid_file)
    algorithms = ["dstar", "astar", "dijkstra", "bfs"]
    results: dict[str, list[float]] = {algo: [] for algo in algorithms}

    print(f"\nBenchmark sur {grid_file} ({num_runs} exécutions par algorithme)")
    print("-" * 60)

    for algo in algorithms:
        print(f"\nTest de {algo.upper()}:")
        for i in range(num_runs):
            # Nouvelle instance de forêt pour chaque test
            forest = Forest(grid_content)

            # Mesure du temps
            start_time = time.perf_counter()
            path = forest.find_path(algorithm=algo)
            end_time = time.perf_counter()

            duration_ms = (end_time - start_time) * 1000  # Conversion en ms
            results[algo].append(duration_ms)

            if path:
                path_length = len(path) - 1
                print(f"Run {i + 1}: {duration_ms:.2f}ms (chemin de longueur {path_length})")
            else:
                print(f"Run {i + 1}: {duration_ms:.2f}ms (pas de chemin trouvé)")

    # Affichage des résultats
    print("\nRésultats:")
    print("-" * 60)
    print(
        f"{'Algorithme':<10} | {'Temps moyen (ms)':<15} | "
        f"{'Temps min (ms)':<15} | {'Temps max (ms)':<15}"
    )
    print("-" * 60)

    for algo in algorithms:
        times = results[algo]
        avg_time = sum(times) / len(times)
        min_time = min(times)
        max_time = max(times)
        print(f"{algo:<10} | {avg_time:15.2f} | {min_time:15.2f} | {max_time:15.2f}")


if __name__ == "__main__":
    run_benchmark("grids/test3.txt")
