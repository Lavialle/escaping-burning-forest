'''
Cette classe définit un objet forêt, qui est une liste d'états "arbres". Pour la partie automate cellulaire,
elle se compose de 3 méthodes :
- generate_forest : génère une liste d'arbres à partir d'une grille
- spread_fire : propage le feu dans la forêt
- display_forest : affiche la forêt sous forme de string avec les positions actuelles et la progression du 
feu.
Les méthodes sort_exits_by_distance et find_path sont utilisées pour trouver le chemin le plus court entre S et E.
La méthode move_to_next_position permet de déplacer S vers la prochaine position et retourne la direction du mouvement.
'''

from .tree import Tree

class Forest:
    def __init__(self, grid):
        self.grid = grid # Grille initiale (liste de strings)
        self.trees = {} # Dictionnaire des arbres {(x,y): Tree}
        self.start_pos = None # Position de départ (S)
        self.exits = [] # Liste des sorties (E)
        self.generate_forest(grid)

    def generate_forest(self, forest):
        """Génère la structure de données de la forêt
        Crée un objet Tree pour chaque position de la grille en associant un caractère à un état
        en le stockant dans le dictionnaire self.trees
        Args:
            forest (list): Grille de la forêt
        """
        for i in range(len(forest)):
            for j in range(len(forest[0])):
                if forest[i][j] == "#":
                    self.trees[(i,j)] = Tree(i, j, 0)
                elif forest[i][j] == "F":
                    self.trees[(i,j)] = Tree(i, j, 1)
                elif forest[i][j] in [".", "S", "E"]:
                    self.trees[(i,j)] = Tree(i, j, 2)
                    if forest[i][j] == "S":
                        self.start_pos = (i, j)
                    elif forest[i][j] == "E":
                        self.exits.append((i, j))

    def spread_fire(self, simulate=False):
        """
        Propage le feu dans la forêt
        Args:
        simulate (bool): Si True, ne modifie pas la forêt mais retourne les positions qui seront en feu
        Returns:
            bool ou set: True si le feu s'est propagé, ou ensemble des positions qui seront en feu si simulate=True
        """
        
        trees_to_burn = set()
        fire_spread = False

        for pos, tree in self.trees.items():
            if tree.state == 1:
                for neighbor in tree.get_neighbors(self):
                    if neighbor.state in [0, 2]:
                        trees_to_burn.add((neighbor.x, neighbor.y))
                        fire_spread = True

        if simulate:
            return trees_to_burn
        
        for pos in trees_to_burn:
            self.trees[pos].state = 1

        return fire_spread

    def sort_exits_by_distance(self):
        """Trie les sorties de la plus proche à la plus éloignée de S"""
        def manhattan_distance(pos1, pos2):
            """Calcule la distance de Manhattan entre deux positions"""
            return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
        
        # Trie les sorties selon leur distance de Manhattan par rapport à S
        self.exits.sort(key=lambda exit_pos: manhattan_distance(self.start_pos, exit_pos))

    def find_path(self, algorithm="dstar"):
        """
        Trouve un chemin sûr de S à E en évitant le feu
        Args:
            algorithm: "dstar", "astar", ou "bfs"
        Returns:
            List[Tuple[int, int]]: Liste des coordonnées du chemin ou None
        """
        if algorithm == "dstar":
            from .algorithms.dstar import DStarPathFinder
            pathfinder = DStarPathFinder(self)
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

    def is_start_blocked(self):
        """Vérifie si S est entouré de murs"""
        start_neighbors = self.trees[self.start_pos].get_neighbors(self)
        return not any(n.state == 2 for n in start_neighbors)    

    def move_to_next_position(self, current_pos, next_pos):
        """
        Déplace S vers la prochaine position et retourne la direction du mouvement
        Args:
            current_pos (tuple): Position actuelle de S
            next_pos (tuple): Prochaine position de S
        Returns: (bool, str) - (True si E est atteint, direction du mouvement)
        """
        if next_pos in self.trees:
            # Détermine la direction du mouvement
            dx = next_pos[0] - current_pos[0]
            dy = next_pos[1] - current_pos[1]
            direction = ''
            if dx == -1:
                direction = 'U'
            elif dx == 1:
                direction = 'D'
            elif dy == -1:
                direction = 'L'
            elif dy == 1:
                direction = 'R'
                
            # Met à jour l'ancienne position
            self.trees[current_pos].state = 2
            # Met à jour la nouvelle position
            self.start_pos = next_pos
            if next_pos == self.exits[0]:
                return True, direction
            return False, direction
        return False, ''

    def display_forest(self):
        """
        Affiche la forêt sous forme de string avec les positions actuelles et la progression du feu
        """
        display_grid = [list(row) for row in self.grid]
        for (i, j), tree in self.trees.items():
            if (i,j) == self.start_pos:
                display_grid[i][j] = "S"
            elif (i,j) in self.exits and tree.state != 1:
                display_grid[i][j] = "E"
            elif tree.state == 0:
                display_grid[i][j] = "#"
            elif tree.state == 1:
                display_grid[i][j] = "F"
            elif tree.state == 2:
                display_grid[i][j] = "."
        for row in display_grid:
            print("".join(row))