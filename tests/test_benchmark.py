from pathlib import Path

import pytest

from escaping_burning_forest.benchmark_algos import run_episode

GRIDS_DIR = Path(__file__).parent.parent / "grids"


@pytest.mark.parametrize("algorithm", ["bfs", "dijkstra", "astar", "dstar"])
def test_episode_runs_to_completion(algorithm: str) -> None:
    grid = (GRIDS_DIR / "grid1.txt").read_text().splitlines()
    stats = run_episode(grid, algorithm)

    assert stats.outcome == "sortie atteinte"
    assert stats.moves > 0
    assert len(stats.plan_calls) >= stats.moves
    assert all(t >= 0 for t in stats.all_times)


def test_episode_dstar_expansion_accounting() -> None:
    grid = (GRIDS_DIR / "grid4.txt").read_text().splitlines()
    stats = run_episode(grid, "dstar")

    assert stats.outcome == "sortie atteinte"
    # Une recherche complète par sortie visée, puis des replans bien moins coûteux
    assert len(stats.initial_times) >= 1
    assert stats.dstar_initial_expansions > 0
    assert stats.dstar_replan_expansions <= stats.dstar_initial_expansions
