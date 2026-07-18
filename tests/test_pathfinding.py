import pytest

from escaping_burning_forest.algorithms.astar import AStarPathFinder
from escaping_burning_forest.algorithms.bfs import BFSPathFinder
from escaping_burning_forest.algorithms.dijkstra import DijkstraPathFinder
from escaping_burning_forest.algorithms.dstar import DStarPathFinder
from escaping_burning_forest.forest import Forest

ALGORITHMS = [AStarPathFinder, BFSPathFinder, DijkstraPathFinder, DStarPathFinder]

SIMPLE_GRID = [
    "####",
    "#SE#",
    "####",
]

BLOCKED_GRID = [
    "#####",
    "#S#E#",
    "#####",
]


@pytest.mark.parametrize("algo", ALGORITHMS)
def test_path_exists(algo: type) -> None:
    forest = Forest(SIMPLE_GRID)
    path = algo(forest).find_safe_path()
    assert path is not None
    assert len(path) == 2


@pytest.mark.parametrize("algo", ALGORITHMS)
def test_blocked_path(algo: type) -> None:
    forest = Forest(BLOCKED_GRID)
    path = algo(forest).find_safe_path()
    assert path is None
