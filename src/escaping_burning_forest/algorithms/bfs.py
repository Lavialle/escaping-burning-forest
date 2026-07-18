"""
L'objectif de cette classe héritée de PathFinder est de trouver un chemin sûr de S à E
en évitant le feu en utilisant l'algorithme BFS 'Breadth-First Search'.
"""

from collections import deque

from ..pathfinder import PathFinder, Pos


class BFSPathFinder(PathFinder):
    def find_safe_path(self) -> list[Pos] | None:
        """BFS avec vérification du feu utilisant la structure Forest"""
        queue: deque[tuple[Pos, int, list[Pos]]] = deque([(self.start_pos, 0, [self.start_pos])])
        visited = {self.start_pos}

        while queue:
            pos, time, path = queue.popleft()
            if pos in self.exits:
                return path

            current_tree = self.forest.trees[pos]
            for neighbor in current_tree.get_neighbors(self.forest):
                next_pos = (neighbor.x, neighbor.y)
                if (
                    neighbor.state == 2  # Chemin accessible
                    and next_pos not in visited
                    and not self.will_burn(next_pos, time + 1)
                ):
                    queue.append((next_pos, time + 1, path + [next_pos]))
                    visited.add(next_pos)

        return None
