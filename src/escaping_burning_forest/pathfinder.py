"""
Cette classe abstraite définit l'interface commune pour tous les algorithmes de pathfinding.
Elle contient une méthode abstraite find_safe_path() implémentée par les classes filles,
ainsi que des utilitaires partagés : distance de Manhattan et prédiction de l'arrivée du feu.
"""

from abc import ABC, abstractmethod
from collections import deque
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .forest import Forest

Pos = tuple[int, int]


def manhattan_distance(pos1: Pos, pos2: Pos) -> int:
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])


class PathFinder(ABC):
    def __init__(self, forest: "Forest") -> None:
        self.forest = forest
        self.start_pos: Pos = forest.start_pos
        self.exits: list[Pos] = forest.exits.copy()
        self.fire_times: dict[Pos, int] = self._compute_fire_times()

    @abstractmethod
    def find_safe_path(self) -> list[Pos] | None:
        """Interface commune pour tous les algorithmes de pathfinding"""

    def _compute_fire_times(self) -> dict[Pos, int]:
        """
        BFS multi-source depuis les foyers : nombre de pas de propagation avant
        que chaque case prenne feu. Le feu se propage à toutes les cases (état 0 et 2),
        donc le graphe du feu couvre toute la grille. Absente du dict = jamais atteinte.
        """
        times: dict[Pos, int] = {}
        queue: deque[Pos] = deque()
        for pos, tree in self.forest.trees.items():
            if tree.state == 1:
                times[pos] = 0
                queue.append(pos)
        while queue:
            pos = queue.popleft()
            for neighbor in self.forest.trees[pos].get_neighbors(self.forest):
                neighbor_pos = (neighbor.x, neighbor.y)
                if neighbor_pos not in times:
                    times[neighbor_pos] = times[pos] + 1
                    queue.append(neighbor_pos)
        return times

    def will_burn(self, pos: Pos, time: int) -> bool:
        """True si la case sera en feu après `time` pas de propagation"""
        return pos in self.fire_times and self.fire_times[pos] <= time

    def manhattan_distance(self, pos1: Pos, pos2: Pos) -> int:
        return manhattan_distance(pos1, pos2)
