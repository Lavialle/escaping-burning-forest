"""
Cette classe implémente l'algorithme D* Lite (lui-même dérivé de l'algorithme A*) pour trouver le chemin le plus court 
en évitant les zones en feu, ainsi que les arbres. Cet algorithme a la particularité d'être optimisé pour la planification 
de chemin en environnement dynamique. Il pourrait s'avérer très utile pour une propagation qui deviendrait probabiliste
et plus déterministe.
La classe DStarNode est une extension de la classe Tree qui contient des informations supplémentaires pour D*.
Elle stocke les valeurs g et rhs utilisées par D*, ainsi que la clé de priorité pour la file de priorité, permet la 
comparaison entre noeuds (méthode __lt__), vérifie la consistance du noeud, fait le lien entre l'algorithme D* et la 
structure Tree.

"""
from ..pathfinder import PathFinder
from heapq import heappush, heappop

class DStarNode:
    def __init__(self, tree):
        self.tree = tree
        self.g = float('inf')   # Estimation du côut depuis l'arbre jusqu'à la sortie
        self.rhs = float('inf') # Coût estimé (one-step lookahead) du chemin depuis le départ jusqu'à cet arbre
        self.key = None         # Clé de priorité pour D*

    def __eq__(self, other):
        """
        Définit l'égalité entre deux arbres
        Retourne True si les coordonnées sont identiques
        Utilisé pour comparer deux arbres : tree1 == tree2
        """
        if other is None:
            return False
        return self.tree.x == other.tree.x and self.tree.y == other.tree.y

    def __lt__(self, other):
        """
        Définit l'ordre de comparaison (<) entre deux arbres
        Utilisé par la file de priorité dans D*
        Compare les clés pour déterminer quel nœud traiter en premier
        """
        if self.key is None:
            return False
        if other.key is None:
            return True
        return self.key < other.key
    
    def __hash__(self):
        """
        Génère un hash unique pour l'arbre basé sur ses coordonnées
        Permet d'utiliser les arbres comme clés dans un dictionnaire
        ou comme éléments dans un set
        """
        return hash((self.tree.x, self.tree.y))

class DStarPathFinder(PathFinder):
    def __init__(self, forest):
        super().__init__(forest)   # Référence à l'objet forest
        self.states = {}        # Dictionnaire des états de la forêt {(x, y): Tree(x, y, state)}
        self.queue = []         # File de priorité pour D* 
        self.start = None       # Etat de départ
        self.goal = None        # Etat d'arrivée
        self.initialize_states()
        
    def initialize_states(self):
        """
        Convertit la forêt en états pour D*
        - Crée un nouvel objet Tree pour chaque position
        - Les stocke dans self.states avec les coordonnées comme clés
        """
        for (x, y), tree in self.forest.trees.items():
            self.states[(x, y)] = DStarNode(tree)

    def calculate_key(self, state):
        """
        Calcule la clé de priorité pour un état
        k1 = min(g, rhs) + h(state)  # f-value avec heuristique
        k2 = min(g, rhs)            # tie-breaker
        Returns: tuple (k1, k2)
        """
        if state is None:
            return (float('inf'), float('inf'))
        k1 = min(state.g, state.rhs) + self.heuristic(state)
        k2 = min(state.g, state.rhs)
        return (k1, k2)

    def heuristic(self, state):
        """
        Estimation de la distance jusqu'à la sortie en utilisant la distance de Manhattan
        - Retourne inf si le chemin n'est pas accessible
        - Calcule la distance de Manhattan (|x1-x2| + |y1-y2|) jusqu'au but
        Returns: float (distance ou inf)
        """
        if state.tree.state != 2:  # Si ce n'est pas un chemin accessible
            return float('inf')
            
        # Distance de Manhattan vers la sortie actuelle
        distance = abs(state.tree.x - self.goal.tree.x) + \
                  abs(state.tree.y - self.goal.tree.y)
        return distance

    def get_walkable_neighbors(self, state):
        """
        Récupère les voisins accessibles
        - Vérifie l'état == 2 (chemin accessible)
        - Convertit les voisins en états D*
        Returns: list[DStarNode]
        """
        walkable = []
        for neighbor in state.tree.get_neighbors(self.forest):
            if neighbor.state == 2:  # Seulement les chemins accessibles
                walkable.append(self.states[(neighbor.x, neighbor.y)])
        return walkable

    def update_vertex(self, state):
        """
        Met à jour un sommet dans la file de priorité
        - Calcule le rhs (coût estimé one-step)
        - Met à jour la clé si g ≠ rhs
        - Gère l'insertion/suppression dans la queue
        """
        if state.tree.state != 2:  # Si ce n'est pas un chemin accessible
            return
            
        if state != self.goal:
            min_cost = float('inf')
            for neighbor in self.get_walkable_neighbors(state):
                cost = self.get_cost(state, neighbor) + neighbor.g
                min_cost = min(min_cost, cost)
            state.rhs = min_cost

        # Met à jour la file de priorité
        if state in self.queue:
            self.queue.remove(state)
        if state.g != state.rhs:
            state.key = self.calculate_key(state)
            heappush(self.queue, state)

    def find_safe_path(self):
        """
        Trouve un chemin sûr en utilisant D*
        Returns:
            List[Tuple[int, int]]: Liste des coordonnées du chemin ou None si pas de chemin
        """
        # Initialise start et goal
        self.start = self.states[self.start_pos]
        self.goal = self.states[self.exits[0]]
        
        # Initialise le goal
        self.goal.rhs = 0
        self.goal.key = self.calculate_key(self.goal)
        heappush(self.queue, self.goal)
        
        # Calcule le chemin
        self.compute_shortest_path()
        
        # Reconstruit le chemin
        path = []
        current = self.start
        while current != self.goal:
            path.append((current.tree.x, current.tree.y))
            neighbors = self.get_walkable_neighbors(current)
            if not neighbors:
                return None
            current = min(neighbors, 
                         key=lambda s: self.get_cost(current, s) + s.g)
            if current.g == float('inf'):
                return None
        path.append((self.goal.tree.x, self.goal.tree.y))
        return path
    
    def compute_shortest_path(self):
        """
        Calcule le chemin le plus court
        - Propage les mises à jour jusqu'à cohérence
        - Met à jour g et rhs
        - Maintient la file de priorité
        """
        while self.queue and (
            self.queue[0].key < self.calculate_key(self.start) or 
            self.start.rhs != self.start.g
        ):
            current = heappop(self.queue)
            
            if current.g > current.rhs:
                current.g = current.rhs
                for neighbor in self.get_walkable_neighbors(current):
                    self.update_vertex(neighbor)
            else:
                current.g = float('inf')
                self.update_vertex(current)
                for neighbor in self.get_walkable_neighbors(current):
                    self.update_vertex(neighbor)

    def get_cost(self, state1, state2):
        """
        Calcule le coût entre deux états adjacents
        - Retourne inf si destination en feu
        - Retourne 1 pour déplacement normal
        Returns: float (1 ou inf)
        """
        if state2.tree.state == 1:  # Feu
            return float('inf')
        return 1  # Coût normal pour un déplacement