"""
L'objectif de cette classe héritée de PathFinder est de trouver un chemin sûr de S à E
en évitant le feu en utilisant l'algorithme de Dijkstra.
"""

from queue import PriorityQueue

from ..pathfinder import PathFinder, Pos


class DijkstraPathFinder(PathFinder):
    def find_safe_path(self) -> list[Pos] | None:
        """
        Implémentation de l'algorithme de Dijkstra avec prise en compte du feu.
        Returns:
            Chemin trouvé ou None
        """
        distances = {self.start_pos: 0}  # Distance depuis le début
        previous: dict[Pos, Pos | None] = {self.start_pos: None}  # Pour reconstruire le chemin
        pq: PriorityQueue[tuple[int, Pos]] = PriorityQueue()
        pq.put((0, self.start_pos))
        visited: set[Pos] = set()

        while not pq.empty():
            current_distance, current_pos = pq.get()

            if current_pos in visited:
                continue

            visited.add(current_pos)

            if current_pos in self.exits:
                return self._construct_path(previous, current_pos)

            current_tree = self.forest.trees[current_pos]
            for neighbor in current_tree.get_neighbors(self.forest):
                next_pos = (neighbor.x, neighbor.y)

                # Vérifie si le voisin est accessible et ne brûlera pas
                if (
                    neighbor.state == 2
                    and next_pos not in visited
                    and not self.will_burn(next_pos, distances[current_pos] + 1)
                ):
                    new_distance = distances[current_pos] + 1

                    if next_pos not in distances or new_distance < distances[next_pos]:
                        distances[next_pos] = new_distance
                        previous[next_pos] = current_pos
                        pq.put((new_distance, next_pos))

        return None

    def _construct_path(self, previous: dict[Pos, Pos | None], end: Pos) -> list[Pos]:
        """Reconstruit le chemin à partir des prédécesseurs"""
        path = []
        current: Pos | None = end
        while current is not None:
            path.append(current)
            current = previous[current]
        return path[::-1]  # Inverse le chemin pour avoir début -> fin
