import random

import pytest

from escaping_burning_forest.algorithms.bfs import BFSPathFinder
from escaping_burning_forest.algorithms.dstar import DStarPathFinder
from escaping_burning_forest.forest import Forest


def random_grid(n: int, density: float, seed: int) -> list[str]:
    rng = random.Random(seed)
    grid = [["." if rng.random() > density else "#" for _ in range(n)] for _ in range(n)]
    for i in range(n):
        grid[i][0] = grid[i][n - 1] = grid[0][i] = grid[n - 1][i] = "#"
    grid[1][1] = "S"
    grid[n - 2][n - 2] = "E"
    return ["".join(row) for row in grid]


def open_grid_with_far_fire(n: int = 15) -> list[str]:
    grid = [["." for _ in range(n)] for _ in range(n)]
    for i in range(n):
        grid[i][0] = grid[i][n - 1] = grid[0][i] = grid[n - 1][i] = "#"
    grid[1][1] = "S"
    grid[6][6] = "E"
    grid[13][13] = "F"
    return ["".join(row) for row in grid]


@pytest.mark.parametrize("seed", range(8))
def test_dstar_is_optimal_like_bfs(seed: int) -> None:
    grid = random_grid(25, 0.25, seed)
    bfs_path = BFSPathFinder(Forest(grid)).find_safe_path()
    dstar_path = DStarPathFinder(Forest(grid)).find_safe_path()
    if bfs_path is None:
        assert dstar_path is None
    else:
        assert dstar_path is not None
        assert len(dstar_path) == len(bfs_path)


def test_planner_persists_and_matches_fresh_replan() -> None:
    forest = Forest(open_grid_with_far_fire())
    path = forest.find_path("dstar")
    assert path is not None
    planner = forest._dstar
    assert planner is not None

    for _ in range(4):
        forest.move_to_next_position(path[0], path[1])
        forest.spread_fire()
        path = forest.find_path("dstar")
        fresh_path = DStarPathFinder(forest).find_safe_path()
        assert forest._dstar is planner
        assert path is not None and fresh_path is not None
        assert len(path) == len(fresh_path)
        assert path[0] == forest.start_pos


def test_replan_is_incremental() -> None:
    forest = Forest(open_grid_with_far_fire())
    path = forest.find_path("dstar")
    assert path is not None
    planner = forest._dstar
    assert planner is not None
    initial_expansions = planner.expansions
    assert initial_expansions > 0

    replan_expansions = 0
    for _ in range(4):
        forest.move_to_next_position(path[0], path[1])
        forest.spread_fire()
        before = planner.expansions
        path = forest.find_path("dstar")
        assert path is not None
        replan_expansions += planner.expansions - before

    # Le suivi du plan avec un feu lointain ne doit presque rien retraiter
    assert replan_expansions <= initial_expansions / 4


def test_planner_reset_when_target_exit_changes() -> None:
    grid = [
        "#######",
        "#S..E.#",
        "#.....#",
        "#...E.#",
        "#######",
    ]
    forest = Forest(grid)
    forest.sort_exits_by_distance()
    forest.find_path("dstar")
    first_planner = forest._dstar
    assert first_planner is not None
    assert first_planner.goal_pos == forest.exits[0]

    forest.exits.pop(0)
    forest.find_path("dstar")
    assert forest._dstar is not first_planner
    assert forest._dstar is not None
    assert forest._dstar.goal_pos == forest.exits[0]
