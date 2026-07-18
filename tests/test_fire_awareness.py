import pytest

from escaping_burning_forest.algorithms.astar import AStarPathFinder
from escaping_burning_forest.algorithms.bfs import BFSPathFinder
from escaping_burning_forest.algorithms.dijkstra import DijkstraPathFinder
from escaping_burning_forest.algorithms.dstar import DStarPathFinder
from escaping_burning_forest.forest import Forest

ALGORITHMS = [AStarPathFinder, BFSPathFinder, DijkstraPathFinder, DStarPathFinder]

CORRIDOR_FIRE_GRID = [
    "#####",
    "#F..#",
    "#####",
]

# Le feu atteint (3,6) au pas 3 alors que l'agent n'y arrive qu'au pas 7 :
# le seul couloir vers E sera coupé, aucun chemin sûr n'existe.
DOOMED_GRID = [
    "#########",
    "#S......#",
    "######.##",
    "###F##.##",
    "######E##",
    "#########",
]

# Même idée mais feu assez loin : l'agent garde toujours un pas d'avance.
ESCAPABLE_GRID = [
    "##########",
    "#S......F#",
    "####.#####",
    "####.#####",
    "####E#####",
    "##########",
]


def test_will_burn_advances_fire_over_time() -> None:
    forest = Forest(CORRIDOR_FIRE_GRID)
    pathfinder = BFSPathFinder(forest)

    assert pathfinder.will_burn((1, 2), 1)
    assert not pathfinder.will_burn((1, 3), 1)
    assert pathfinder.will_burn((1, 3), 2)
    assert not pathfinder.will_burn((1, 3), 0)


@pytest.mark.parametrize("algo", ALGORITHMS)
def test_no_path_through_future_fire(algo: type) -> None:
    forest = Forest(DOOMED_GRID)
    assert algo(forest).find_safe_path() is None


@pytest.mark.parametrize("algo", ALGORITHMS)
def test_path_exists_when_fire_is_far(algo: type) -> None:
    forest = Forest(ESCAPABLE_GRID)
    path = algo(forest).find_safe_path()
    assert path is not None
    assert path[0] == (1, 1)
    assert path[-1] == (4, 4)
