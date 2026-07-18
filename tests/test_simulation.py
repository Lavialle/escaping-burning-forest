import sys
from pathlib import Path

import pytest

from escaping_burning_forest.autotraj import main
from escaping_burning_forest.forest import Forest

GRIDS_DIR = Path(__file__).parent.parent / "grids"
DELTAS = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}


def replay_is_valid(grid: list[str], moves: str) -> bool:
    """Rejoue la trajectoire : chaque pas doit tomber sur une case praticable
    au moment du pas (le feu se propage après chaque mouvement), et le dernier
    pas doit atteindre une sortie."""
    forest = Forest(grid)
    exits = set(forest.exits)
    pos = forest.start_pos
    for i, move in enumerate(moves):
        delta = DELTAS[move]
        pos = (pos[0] + delta[0], pos[1] + delta[1])
        if pos not in forest.trees or forest.trees[pos].state != 2:
            return False
        if i < len(moves) - 1:
            forest.spread_fire()
            if forest.trees[pos].state == 1:
                return False
    return pos in exits


@pytest.mark.parametrize("grid_name", ["grid1.txt", "grid2.txt", "grid3.txt", "grid4.txt"])
@pytest.mark.parametrize("algorithm", ["bfs", "dijkstra", "astar", "dstar"])
def test_trajectory_is_replayable(
    grid_name: str, algorithm: str, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    grid_path = GRIDS_DIR / grid_name
    monkeypatch.setattr(sys, "argv", ["autotraj", str(grid_path), algorithm])

    try:
        main()
    except SystemExit:
        # Aucun chemin sûr trouvé : acceptable, mais jamais de mort en cours de route
        out = capsys.readouterr().out
        assert "rattrapé par le feu" not in out
        return

    out = capsys.readouterr().out
    moves = out.split("Chemin parcouru : ")[1].split()[0]
    grid = grid_path.read_text().splitlines()
    assert replay_is_valid(grid, moves), f"trajectoire invalide : {moves}"
