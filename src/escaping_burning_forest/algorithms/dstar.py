"""
Cette classe implémente l'algorithme D* Lite (dérivé de A*) pour trouver le chemin le plus
court en évitant les zones en feu, ainsi que les arbres. Cet algorithme est optimisé pour la
planification de chemin en environnement dynamique.
La classe DStarNode enveloppe un Tree et stocke les valeurs g et rhs utilisées par D*,
ainsi que la clé de priorité pour la file de priorité.
"""

from heapq import heapify, heappop, heappush
from typing import TYPE_CHECKING

from ..pathfinder import PathFinder, Pos
from ..tree import Tree

if TYPE_CHECKING:
    from ..forest import Forest

Key = tuple[float, float]


class DStarNode:
    def __init__(self, tree: Tree) -> None:
        self.tree = tree
        self.g = float("inf")  # Estimation du coût depuis l'arbre jusqu'à la sortie
        self.rhs = float("inf")  # Coût estimé (one-step lookahead)
        self.key: Key | None = None  # Clé de priorité pour D*

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DStarNode):
            return NotImplemented
        return self.tree == other.tree

    def __lt__(self, other: "DStarNode") -> bool:
        if self.key is None:
            return False
        if other.key is None:
            return True
        return self.key < other.key

    def __hash__(self) -> int:
        return hash(self.tree)


class DStarPathFinder(PathFinder):
    def __init__(self, forest: "Forest") -> None:
        super().__init__(forest)
        self.states: dict[Pos, DStarNode] = {}  # Etats D* de la forêt
        self.queue: list[DStarNode] = []  # File de priorité pour D*
        self.start: DStarNode | None = None
        self.goal: DStarNode | None = None
        self.initialize_states()

    def initialize_states(self) -> None:
        """Convertit la forêt en états pour D*"""
        for (x, y), tree in self.forest.trees.items():
            self.states[(x, y)] = DStarNode(tree)

    def calculate_key(self, state: DStarNode | None) -> Key:
        """
        Calcule la clé de priorité pour un état
        k1 = min(g, rhs) + h(state)  # f-value avec heuristique
        k2 = min(g, rhs)             # tie-breaker
        """
        if state is None:
            return (float("inf"), float("inf"))
        k1 = min(state.g, state.rhs) + self.heuristic(state)
        k2 = min(state.g, state.rhs)
        return (k1, k2)

    def heuristic(self, state: DStarNode) -> float:
        """Distance de Manhattan jusqu'à la sortie, inf si la case n'est pas praticable"""
        if state.tree.state != 2:
            return float("inf")
        assert self.goal is not None
        return self.manhattan_distance(
            (state.tree.x, state.tree.y), (self.goal.tree.x, self.goal.tree.y)
        )

    def get_walkable_neighbors(self, state: DStarNode) -> list[DStarNode]:
        """Voisins praticables (état 2) et non condamnés par le feu"""
        walkable = []
        for neighbor in state.tree.get_neighbors(self.forest):
            pos = (neighbor.x, neighbor.y)
            if neighbor.state == 2 and self._is_safe(pos):
                walkable.append(self.states[pos])
        return walkable

    def _is_safe(self, pos: Pos) -> bool:
        """
        La recherche arrière ne connaît pas l'instant d'arrivée sur une case :
        on utilise la distance de Manhattan depuis S comme borne inférieure.
        Une case qui brûle avant cette borne est garantie mortelle.
        """
        return not self.will_burn(pos, self.manhattan_distance(self.start_pos, pos))

    def update_vertex(self, state: DStarNode) -> None:
        """
        Met à jour un sommet dans la file de priorité
        - Calcule le rhs (coût estimé one-step)
        - Met à jour la clé si g ≠ rhs
        - Gère l'insertion/suppression dans la queue
        """
        if state.tree.state != 2:
            return

        if state != self.goal:
            min_cost = float("inf")
            for neighbor in self.get_walkable_neighbors(state):
                cost = self.get_cost(state, neighbor) + neighbor.g
                min_cost = min(min_cost, cost)
            state.rhs = min_cost

        if state in self.queue:
            self.queue.remove(state)
            heapify(self.queue)  # list.remove casse l'invariant du tas
        if state.g != state.rhs:
            state.key = self.calculate_key(state)
            heappush(self.queue, state)

    def find_safe_path(self) -> list[Pos] | None:
        """
        Trouve un chemin sûr en utilisant D*
        Returns:
            Liste des coordonnées du chemin ou None si pas de chemin
        """
        self.start = self.states[self.start_pos]
        self.goal = self.states[self.exits[0]]

        self.goal.rhs = 0
        self.goal.key = self.calculate_key(self.goal)
        heappush(self.queue, self.goal)

        self.compute_shortest_path()

        # Reconstruit le chemin
        path = []
        current = self.start
        while current != self.goal:
            path.append((current.tree.x, current.tree.y))
            neighbors = self.get_walkable_neighbors(current)
            if not neighbors:
                return None
            current = min(neighbors, key=lambda s: self.get_cost(current, s) + s.g)
            if current.g == float("inf"):
                return None
        path.append((self.goal.tree.x, self.goal.tree.y))
        return path

    def compute_shortest_path(self) -> None:
        """
        Calcule le chemin le plus court
        - Propage les mises à jour jusqu'à cohérence
        - Met à jour g et rhs
        - Maintient la file de priorité
        """
        assert self.start is not None
        while self.queue and (
            self.queue[0].key < self.calculate_key(self.start) or self.start.rhs != self.start.g
        ):
            current = heappop(self.queue)

            if current.g > current.rhs:
                current.g = current.rhs
                for neighbor in self.get_walkable_neighbors(current):
                    self.update_vertex(neighbor)
            else:
                current.g = float("inf")
                self.update_vertex(current)
                for neighbor in self.get_walkable_neighbors(current):
                    self.update_vertex(neighbor)

    def get_cost(self, state1: DStarNode, state2: DStarNode) -> float:
        """Coût entre deux états adjacents : inf si destination en feu, 1 sinon"""
        if state2.tree.state == 1:
            return float("inf")
        return 1
