"""
Cette classe a pour but de créer un objet arbre, défini par ses coordonnées x et y dans la forêt
ainsi que son état (pour la partie automate cellulaire).
"""

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .forest import Forest


class Tree:
    def __init__(self, x: int, y: int, state: int) -> None:
        self.x = x
        self.y = y
        self.state = (
            state  # 0 arbre sain (contournable), 1 case en feu, 2 chemin accessible (inflammable)
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Tree):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        return hash((self.x, self.y))

    def get_neighbors(self, forest: "Forest") -> list["Tree"]:
        """Voisins existants dans les 4 directions cardinales"""
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_pos = (self.x + dx, self.y + dy)
            if new_pos in forest.trees:
                neighbors.append(forest.trees[new_pos])
        return neighbors
