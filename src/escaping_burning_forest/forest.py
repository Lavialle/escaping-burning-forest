"""
Cette classe définit un objet forêt, qui est une liste d'états "arbres".
Pour la partie automate cellulaire, elle se compose de 3 méthodes :
- generate_forest : génère une liste d'arbres à partir d'une grille
- spread_fire : propage le feu dans la forêt
- display_forest : affiche la forêt avec les positions actuelles et la progression du feu

Les méthodes sort_exits_by_distance et find_path sont utilisées pour trouver le chemin le plus
court entre S et E. La méthode move_to_next_position permet de déplacer S vers la prochaine
position et retourne la direction du mouvement.
"""

from typing import TYPE_CHECKING

from .pathfinder import PathFinder, Pos, manhattan_distance
from .tree import Tree

if TYPE_CHECKING:
    from .algorithms.dstar import DStarPathFinder


class Forest:
    def __init__(self, grid: list[str]) -> None:
        self.grid = grid  # Grille initiale (liste de strings)
        self.trees: dict[Pos, Tree] = {}  # Dictionnaire des arbres {(x,y): Tree}
        self.start_pos: Pos = (-1, -1)  # Position de départ (S)
        self.exits: list[Pos] = []  # Liste des sorties (E)
        self.fire_ticks = 0  # Nombre de pas de propagation effectués
        self._dstar: DStarPathFinder | None = None  # Planificateur persistant entre les ticks
        self.generate_forest(grid)

    def generate_forest(self, forest: list[str]) -> None:
        """Crée un Tree par position de la grille en associant un caractère à un état"""
        for i in range(len(forest)):
            for j in range(len(forest[0])):
                if forest[i][j] == "#":
                    self.trees[(i, j)] = Tree(i, j, 0)
                elif forest[i][j] == "F":
                    self.trees[(i, j)] = Tree(i, j, 1)
                elif forest[i][j] in [".", "S", "E"]:
                    self.trees[(i, j)] = Tree(i, j, 2)
                    if forest[i][j] == "S":
                        self.start_pos = (i, j)
                    elif forest[i][j] == "E":
                        self.exits.append((i, j))

    def spread_fire(self, simulate: bool = False) -> set[Pos]:
        """
        Propage le feu d'un pas dans la forêt.
        Args:
            simulate: si True, ne modifie pas la forêt
        Returns:
            Ensemble des positions qui prennent feu à ce pas
        """
        trees_to_burn: set[Pos] = set()

        for tree in self.trees.values():
            if tree.state == 1:
                for neighbor in tree.get_neighbors(self):
                    if neighbor.state in [0, 2]:
                        trees_to_burn.add((neighbor.x, neighbor.y))

        if simulate:
            return trees_to_burn

        for pos in trees_to_burn:
            self.trees[pos].state = 1
        self.fire_ticks += 1

        return trees_to_burn

    def sort_exits_by_distance(self) -> None:
        """Trie les sorties de la plus proche à la plus éloignée de S"""
        self.exits.sort(key=lambda exit_pos: manhattan_distance(self.start_pos, exit_pos))

    def find_path(self, algorithm: str = "dstar") -> list[Pos] | None:
        """
        Trouve un chemin sûr de S à E en évitant le feu
        Args:
            algorithm: "dstar", "astar", "dijkstra" ou "bfs"
        Returns:
            Liste des coordonnées du chemin ou None
        """
        if algorithm == "dstar":
            from .algorithms.dstar import DStarPathFinder

            # Instance persistante tant que la sortie visée ne change pas :
            # les appels suivants replanifient incrémentalement (D* Lite)
            if self._dstar is None or self._dstar.goal_pos != self.exits[0]:
                self._dstar = DStarPathFinder(self)
            pathfinder: PathFinder = self._dstar
        elif algorithm == "astar":
            from .algorithms.astar import AStarPathFinder

            pathfinder = AStarPathFinder(self)
        elif algorithm == "bfs":
            from .algorithms.bfs import BFSPathFinder

            pathfinder = BFSPathFinder(self)
        elif algorithm == "dijkstra":
            from .algorithms.dijkstra import DijkstraPathFinder

            pathfinder = DijkstraPathFinder(self)
        else:
            raise ValueError(f"Unknown algorithm: {algorithm}")

        return pathfinder.find_safe_path()

    def is_start_blocked(self) -> bool:
        """Vérifie si S est entouré de murs"""
        start_neighbors = self.trees[self.start_pos].get_neighbors(self)
        return not any(n.state == 2 for n in start_neighbors)

    def move_to_next_position(self, current_pos: Pos, next_pos: Pos) -> tuple[bool, str]:
        """
        Déplace S vers la prochaine position.
        Returns: (True si une sortie E est atteinte, direction du mouvement)
        """
        if next_pos in self.trees:
            dx = next_pos[0] - current_pos[0]
            dy = next_pos[1] - current_pos[1]
            direction = ""
            if dx == -1:
                direction = "U"
            elif dx == 1:
                direction = "D"
            elif dy == -1:
                direction = "L"
            elif dy == 1:
                direction = "R"

            self.trees[current_pos].state = 2
            self.start_pos = next_pos
            # BFS/Dijkstra peuvent viser n'importe quelle sortie, pas seulement exits[0]
            if next_pos in self.exits:
                return True, direction
            return False, direction
        return False, ""

    def display_forest(self) -> None:
        """Affiche la forêt avec les positions actuelles et la progression du feu"""
        display_grid = [list(row) for row in self.grid]
        for (i, j), tree in self.trees.items():
            if (i, j) == self.start_pos:
                display_grid[i][j] = "S"
            elif (i, j) in self.exits and tree.state != 1:
                display_grid[i][j] = "E"
            elif tree.state == 0:
                display_grid[i][j] = "#"
            elif tree.state == 1:
                display_grid[i][j] = "F"
            elif tree.state == 2:
                display_grid[i][j] = "."
        for row in display_grid:
            print("".join(row))
