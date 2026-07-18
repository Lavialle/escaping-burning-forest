"""
Benchmark des algorithmes de pathfinding, sous deux régimes complémentaires :

1. Coût d'amorçage (one-shot) : une seule planification sur une forêt neuve.
   C'est le régime où A* domine par construction — D* Lite y paie son
   infrastructure (recherche arrière, états g/rhs) sans jamais l'amortir.

2. Régime établi (épisode complet) : la boucle réelle plan → pas → propagation
   → replanification, jusqu'à la sortie ou la mort. C'est le seul régime où la
   persistance de D* Lite peut se rentabiliser : l'instance survit d'un tick à
   l'autre et ne retraite que la région affectée par les changements, là où les
   autres algorithmes repartent de zéro à chaque tick.
"""

import argparse
import statistics
import time
from dataclasses import dataclass, field

from .error_handler import ErrorHandler
from .forest import Forest

ALGORITHMS = ["bfs", "dijkstra", "astar", "dstar"]


@dataclass
class EpisodeStats:
    outcome: str = "abandon (garde-fou)"
    moves: int = 0
    # (durée ms, appel initial ?) — « initial » = l'appel a construit un nouveau
    # planificateur D* (une recherche complète) ; toujours False hors dstar,
    # où chaque appel est de toute façon une planification à neuf.
    plan_calls: list[tuple[float, bool]] = field(default_factory=list)
    dstar_initial_expansions: int = 0
    dstar_replan_expansions: int = 0

    @property
    def all_times(self) -> list[float]:
        return [t for t, _ in self.plan_calls]

    @property
    def initial_times(self) -> list[float]:
        return [t for t, initial in self.plan_calls if initial]

    @property
    def replan_times(self) -> list[float]:
        return [t for t, initial in self.plan_calls if not initial]


def run_episode(grid_content: list[str], algorithm: str) -> EpisodeStats:
    """
    Rejoue la boucle de simulation d'autotraj (sans affichage) en chronométrant
    chaque appel de planification. Pour D* Lite, Forest réutilise la même
    instance tant que la sortie visée ne change pas : les appels après la
    construction sont des replanifications incrémentales.
    """
    forest = Forest(grid_content)
    forest.sort_exits_by_distance()
    has_fire = any(tree.state == 1 for tree in forest.trees.values())

    stats = EpisodeStats()
    initial_marks: dict[int, int] = {}  # id(planificateur) -> expansions de sa recherche initiale
    planners = []

    for _ in range(10 * len(forest.trees)):  # garde-fou anti-boucle infinie
        if forest.is_start_blocked():
            stats.outcome = "bloqué (S entouré)"
            break

        previous_planner = forest._dstar
        t0 = time.perf_counter()
        path = forest.find_path(algorithm=algorithm)
        elapsed_ms = (time.perf_counter() - t0) * 1000

        is_initial = False
        if algorithm == "dstar" and forest._dstar is not previous_planner:
            is_initial = True
            planners.append(forest._dstar)
            initial_marks[id(forest._dstar)] = forest._dstar.expansions
        stats.plan_calls.append((elapsed_ms, is_initial))

        if not path:
            forest.exits.pop(0)
            if not forest.exits:
                stats.outcome = "aucune sortie accessible"
                break
            continue

        reached_goal, _ = forest.move_to_next_position(path[0], path[1])
        stats.moves += 1
        if reached_goal:
            stats.outcome = "sortie atteinte"
            break

        if has_fire:
            forest.spread_fire()
            if forest.trees[forest.start_pos].state == 1:
                stats.outcome = "rattrapé par le feu"
                break

    if planners:
        stats.dstar_initial_expansions = sum(initial_marks.values())
        total = sum(p.expansions for p in planners)
        stats.dstar_replan_expansions = total - stats.dstar_initial_expansions
    return stats


def run_oneshot_benchmark(grid_content: list[str], num_runs: int) -> None:
    print()
    print("=" * 72)
    print("1) COÛT D'AMORÇAGE — une planification unique sur une forêt neuve")
    print("   Mesure le temps du premier plan, sans rien réutiliser ensuite.")
    print("   D* Lite paie ici son infrastructure sans l'amortir : lire sa ligne")
    print("   comme un coût de démarrage, pas comme sa performance en régime établi.")
    print("=" * 72)

    results: dict[str, list[float]] = {algo: [] for algo in ALGORITHMS}
    for algo in ALGORITHMS:
        for _ in range(num_runs):
            forest = Forest(grid_content)
            t0 = time.perf_counter()
            forest.find_path(algorithm=algo)
            results[algo].append((time.perf_counter() - t0) * 1000)

    print(f"\n{'Algorithme':<10} | {'moyen (ms)':>10} | {'min (ms)':>10} | {'max (ms)':>10}")
    print("-" * 50)
    for algo, times in results.items():
        print(
            f"{algo:<10} | {sum(times) / len(times):>10.2f} | "
            f"{min(times):>10.2f} | {max(times):>10.2f}"
        )


def run_episode_benchmark(grid_content: list[str], num_runs: int) -> None:
    print()
    print("=" * 72)
    print("2) RÉGIME ÉTABLI — épisode complet : plan → pas → propagation → replan")
    print("   Simule la boucle réelle jusqu'à la sortie (ou la mort). D* Lite")
    print("   persiste entre les ticks et ne retraite que la région affectée ;")
    print("   les autres replanifient à neuf à chaque tick. Les colonnes")
    print("   « par tick » et « total planif » sont les mesures de ce régime.")
    print("=" * 72)

    per_tick: dict[str, float] = {}

    print(
        f"\n{'Algorithme':<10} | {'issue':<22} | {'pas':>4} | "
        f"{'par tick (méd)':>14} | {'total planif':>12}"
    )
    print("-" * 76)
    dstar_stats: EpisodeStats | None = None
    dstar_episodes: list[EpisodeStats] = []
    for algo in ALGORITHMS:
        # Les épisodes sont déterministes : les runs ne servent qu'à stabiliser les temps
        episodes = [run_episode(grid_content, algo) for _ in range(num_runs)]
        stats = episodes[0]
        per_tick[algo] = statistics.median(t for e in episodes for t in e.all_times)
        total = statistics.median(sum(e.all_times) for e in episodes)
        print(
            f"{algo:<10} | {stats.outcome:<22} | {stats.moves:>4} | "
            f"{per_tick[algo]:>11.2f} ms | {total:>9.2f} ms"
        )
        if algo == "dstar":
            dstar_stats, dstar_episodes = stats, episodes

    if dstar_stats is not None and dstar_stats.plan_calls:
        n_initial = len(dstar_stats.initial_times)
        n_replan = len(dstar_stats.replan_times)
        print("\nDétail D* Lite :")
        print(
            f"  {n_initial} recherche(s) complète(s) (une par sortie visée) : "
            f"{dstar_stats.dstar_initial_expansions} expansions, "
            f"méd {statistics.median(t for e in dstar_episodes for t in e.initial_times):.2f} ms"
        )
        if n_replan:
            replan_med = statistics.median(t for e in dstar_episodes for t in e.replan_times)
            print(
                f"  {n_replan} replanification(s) incrémentale(s) : "
                f"{dstar_stats.dstar_replan_expansions} expansions cumulées "
                f"(~{dstar_stats.dstar_replan_expansions / n_replan:.1f}/tick), "
                f"méd {replan_med:.2f} ms — seule la région affectée est retraitée"
            )

            print("\nVerdict D* Lite vs A* sur cette grille :")
            d_init = statistics.median(t for e in dstar_episodes for t in e.initial_times)
            d_replan, a_tick = replan_med, per_tick["astar"]
            if d_replan >= a_tick:
                print(
                    f"  replan D* ({d_replan:.2f} ms/tick) pas plus rapide qu'un A* à neuf "
                    f"({a_tick:.2f} ms/tick) : la persistance ne se rentabilise pas ici "
                    "(grille trop petite ou trop de changements par tick)."
                )
            elif d_init <= a_tick:
                print("  D* Lite est rentable dès le premier tick sur cette grille.")
            else:
                crossover = (d_init - a_tick) / (a_tick - d_replan)
                print(
                    f"  surcoût initial {d_init - a_tick:.2f} ms, "
                    f"gain {a_tick - d_replan:.2f} ms/tick "
                    f"→ D* Lite devient rentable après ~{crossover:.0f} ticks d'épisode."
                )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Benchmark des algorithmes : coût d'amorçage (one-shot) et régime établi "
        "(épisode complet avec replanification par tick)."
    )
    parser.add_argument("grid", nargs="?", default="grids/grid4.txt", help="fichier de grille")
    parser.add_argument("--runs", type=int, default=5, help="exécutions par mesure (défaut : 5)")
    args = parser.parse_args()

    grid_content = ErrorHandler.read_grid_file(args.grid)
    grid_content = ErrorHandler.check_grid_size(grid_content)
    grid_content = ErrorHandler.check_grid_content(grid_content)

    print(
        f"Benchmark sur {args.grid} ({len(grid_content)}x{len(grid_content[0])}, "
        f"{args.runs} runs par mesure)"
    )
    run_oneshot_benchmark(grid_content, args.runs)
    run_episode_benchmark(grid_content, args.runs)


if __name__ == "__main__":
    main()
