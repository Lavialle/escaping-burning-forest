from escaping_burning_forest.forest import Forest

SIMPLE_FIRE_GRID = [
    "#####",
    "#..F#",
    "#...#",
    "#####",
]

MULTI_FIRE_GRID = [
    "######",
    "#F..F#",
    "#....#",
    "######",
]


def test_fire_spreads() -> None:
    forest = Forest(SIMPLE_FIRE_GRID)
    assert forest.trees[(1, 3)].state == 1

    new_fires = forest.spread_fire(simulate=True)
    assert new_fires == {(2, 3), (1, 2), (0, 3), (1, 4)}


def test_multiple_fire_sources() -> None:
    forest = Forest(MULTI_FIRE_GRID)
    for pos in [(1, 1), (1, 4)]:
        assert forest.trees[pos].state == 1

    new_fires = forest.spread_fire(simulate=True)
    assert (1, 2) in new_fires


def test_fire_simulation_does_not_mutate() -> None:
    forest = Forest(SIMPLE_FIRE_GRID)
    initial_state = {pos: tree.state for pos, tree in forest.trees.items()}

    forest.spread_fire(simulate=True)

    current_state = {pos: tree.state for pos, tree in forest.trees.items()}
    assert initial_state == current_state
