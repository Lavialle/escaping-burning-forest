"""
Cette classe implémente l'algorithme D* Lite (Koenig & Likhachev 2002) : recherche arrière
depuis la sortie, persistante entre les ticks. Le premier appel à find_safe_path calcule le
plan complet ; les appels suivants se resynchronisent avec la forêt (cases nouvellement en
feu, déplacement de S) et ne retraitent que la région affectée, avec l'offset k_m du papier
pour ne pas recalculer les clés existantes quand S se déplace.
La file de priorité utilise la suppression paresseuse : les entrées obsolètes sont ignorées
au pop au lieu d'être retirées (list.remove + heapify serait O(n) par mise à jour).
"""

from heapq import heappop, heappush
from itertools import count
from typing import TYPE_CHECKING

from ..pathfinder import PathFinder, Pos
from ..tree import Tree

if TYPE_CHECKING:
    from ..forest import Forest

Key = tuple[float, float]
INF = float("inf")


class DStarNode:
    def __init__(self, tree: Tree) -> None:
        self.tree = tree
        self.g = INF  # Coût estimé de l'arbre jusqu'à la sortie
        self.rhs = INF  # Coût one-step lookahead
        self.queue_key: Key | None = None  # Clé de la dernière insertion dans la file
        self.in_queue = False

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DStarNode):
            return NotImplemented
        return self.tree == other.tree

    def __hash__(self) -> int:
        return hash(self.tree)


class DStarPathFinder(PathFinder):
    def __init__(self, forest: "Forest") -> None:
        super().__init__(forest)
        self.goal_pos: Pos = self.exits[0]
        self.states: dict[Pos, DStarNode] = {
            pos: DStarNode(tree) for pos, tree in forest.trees.items()
        }
        self.start = self.states[self.start_pos]
        self.goal = self.states[self.goal_pos]
        self.queue: list[tuple[Key, int, DStarNode]] = []
        self._counter = count()
        self.k_m = 0.0
        # Décalage temporel : fire_times est relatif à l'état du feu à la construction
        self._ticks0 = forest.fire_ticks
        self._burning = {pos for pos, tree in forest.trees.items() if tree.state == 1}
        self._safe: dict[Pos, bool] = {}
        self._refresh_safety()
        self._initialized = False
        self.expansions = 0  # Compteur de pops utiles (instrumentation des benchmarks)

    def _refresh_safety(self) -> list[Pos]:
        """
        Recalcule le statut sûr/condamné de chaque case praticable et retourne celles
        qui ont changé. La recherche arrière ne connaît pas l'instant d'arrivée sur une
        case : la distance de Manhattan depuis S (plus les ticks écoulés) sert de borne
        inférieure — une case qui brûle avant cette borne est garantie mortelle.
        Balayage O(V) en opérations simples ; le travail coûteux (tas, rhs) reste local.
        """
        elapsed = self.forest.fire_ticks - self._ticks0
        flips = []
        for pos, tree in self.forest.trees.items():
            if tree.state != 2:
                continue
            safe = not self.will_burn(pos, elapsed + self.manhattan_distance(self.start_pos, pos))
            if self._safe.get(pos) != safe:
                self._safe[pos] = safe
                flips.append(pos)
        return flips

    def _sync_with_forest(self) -> None:
        """Absorbe les changements survenus depuis le dernier appel (feu, déplacement de S)"""
        new_start = self.forest.start_pos
        if new_start != self.start_pos:
            self.k_m += self.manhattan_distance(self.start_pos, new_start)
            self.start_pos = new_start
            self.start = self.states[new_start]

        newly_burned = []
        for pos, tree in self.forest.trees.items():
            if tree.state == 1 and pos not in self._burning:
                self._burning.add(pos)
                newly_burned.append(pos)

        for pos in set(newly_burned) | set(self._refresh_safety()):
            node = self.states[pos]
            self.update_vertex(node)
            for neighbor in node.tree.get_neighbors(self.forest):
                self.update_vertex(self.states[(neighbor.x, neighbor.y)])

    def calculate_key(self, node: DStarNode) -> Key:
        """k1 = min(g, rhs) + h(node, start) + k_m ; k2 = min(g, rhs) en tie-breaker"""
        k2 = min(node.g, node.rhs)
        h = self.manhattan_distance((node.tree.x, node.tree.y), self.start_pos)
        return (k2 + h + self.k_m, k2)

    def _push(self, node: DStarNode, key: Key) -> None:
        node.queue_key = key
        node.in_queue = True
        heappush(self.queue, (key, next(self._counter), node))

    def _peek(self) -> tuple[Key, DStarNode] | tuple[None, None]:
        """Sommet valide de la file, en purgeant les entrées obsolètes"""
        while self.queue:
            key, _, node = self.queue[0]
            if node.in_queue and key == node.queue_key:
                return key, node
            heappop(self.queue)
        return None, None

    def get_walkable_neighbors(self, node: DStarNode) -> list[DStarNode]:
        """Voisins praticables (état 2) et non condamnés par le feu"""
        walkable = []
        for neighbor in node.tree.get_neighbors(self.forest):
            pos = (neighbor.x, neighbor.y)
            if neighbor.state == 2 and self._safe.get(pos, False):
                walkable.append(self.states[pos])
        return walkable

    def update_vertex(self, node: DStarNode) -> None:
        """Recalcule le rhs d'un sommet et le (ré)insère dans la file s'il est incohérent"""
        if node.tree.state != 2:
            node.in_queue = False
            return
        if node != self.goal:
            costs = [
                self.get_cost(node, neighbor) + neighbor.g
                for neighbor in self.get_walkable_neighbors(node)
            ]
            node.rhs = min(costs) if costs else INF
        node.in_queue = False  # Suppression paresseuse de l'éventuelle entrée précédente
        if node.g != node.rhs:
            self._push(node, self.calculate_key(node))

    def find_safe_path(self) -> list[Pos] | None:
        """
        Premier appel : plan complet. Appels suivants sur la même instance :
        resynchronisation avec la forêt puis replanification incrémentale.
        """
        if not self._initialized:
            self.goal.rhs = 0
            self._push(self.goal, self.calculate_key(self.goal))
            self._initialized = True
        else:
            self._sync_with_forest()

        self.compute_shortest_path()
        return self._extract_path()

    def compute_shortest_path(self) -> None:
        """Propage les mises à jour jusqu'à cohérence du start (boucle du papier D* Lite)"""
        while True:
            top_key, top = self._peek()
            if top is None or top_key is None:
                break
            start_key = self.calculate_key(self.start)
            if not (top_key < start_key or self.start.rhs != self.start.g):
                break
            heappop(self.queue)
            top.in_queue = False
            self.expansions += 1

            k_new = self.calculate_key(top)
            if top_key < k_new:
                # Clé périmée (déplacement de S via k_m) : réinsertion sans retraitement
                self._push(top, k_new)
            elif top.g > top.rhs:
                top.g = top.rhs
                for neighbor in self.get_walkable_neighbors(top):
                    self.update_vertex(neighbor)
            else:
                top.g = INF
                self.update_vertex(top)
                for neighbor in self.get_walkable_neighbors(top):
                    self.update_vertex(neighbor)

    def _extract_path(self) -> list[Pos] | None:
        if self.start.g == INF:
            return None
        path = [self.start_pos]
        current = self.start
        while current != self.goal:
            neighbors = self.get_walkable_neighbors(current)
            if not neighbors:
                return None
            current = min(neighbors, key=lambda s: self.get_cost(current, s) + s.g)
            if current.g == INF:
                return None
            path.append((current.tree.x, current.tree.y))
        return path

    def get_cost(self, state1: DStarNode, state2: DStarNode) -> float:
        """Coût uniforme ; point d'extension pour des coûts pondérés par le risque"""
        return 1.0
