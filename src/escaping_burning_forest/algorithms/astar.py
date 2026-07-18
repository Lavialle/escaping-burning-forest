"""
L'objectif de cette classe héritée de PathFinder est de trouver un chemin sûr de S à E
en évitant le feu en utilisant l'algorithme A* 'A-Star'.
"""

from heapq import heappop, heappush
from typing import TYPE_CHECKING

from ..pathfinder import PathFinder, Pos

if TYPE_CHECKING:
    from ..forest import Forest


class AStarPathFinder(PathFinder):
    def __init__(self, forest: "Forest") -> None:
        super().__init__(forest)
        self.closed_set: set[Pos] = set()  # Noeuds déjà évalués
        self.came_from: dict[Pos, Pos] = {}  # Pour reconstruire le chemin efficacement

    def find_safe_path(self) -> list[Pos] | None:
        """A* avec vérification du feu"""
        return self._astar_to_exit(self.exits[0])

    def _astar_to_exit(self, exit_pos: Pos) -> list[Pos] | None:
        """A* optimisé vers une sortie spécifique"""
        self.closed_set.clear()
        self.came_from.clear()

        # (f_score, time, pos)
        open_set: list[tuple[int, int, Pos]] = [(0, 0, self.start_pos)]
        g_score = {self.start_pos: 0}

        while open_set:
            f, time, current = heappop(open_set)

            if current == exit_pos:
                return self._reconstruct_path(current)

            if current in self.closed_set:
                continue

            self.closed_set.add(current)
            current_tree = self.forest.trees[current]

            # Préfiltre les voisins valides
            valid_neighbors = [
                (neighbor.x, neighbor.y)
                for neighbor in current_tree.get_neighbors(self.forest)
                if (
                    neighbor.state == 2  # Chemin accessible
                    and (neighbor.x, neighbor.y) not in self.closed_set
                    and not self.will_burn((neighbor.x, neighbor.y), time + 1)
                )
            ]

            for next_pos in valid_neighbors:
                tentative_g = g_score[current] + 1

                if next_pos not in g_score or tentative_g < g_score[next_pos]:
                    self.came_from[next_pos] = current
                    g_score[next_pos] = tentative_g
                    f_score = tentative_g + self.manhattan_distance(next_pos, exit_pos)
                    heappush(open_set, (f_score, time + 1, next_pos))

        return None

    def _reconstruct_path(self, current: Pos) -> list[Pos]:
        """Reconstruction efficace du chemin"""
        path = [current]
        while current in self.came_from:
            current = self.came_from[current]
            path.append(current)
        return path[::-1]  # Inverse le chemin pour avoir start -> goal
