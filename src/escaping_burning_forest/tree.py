'''
Cette classe a pour but de créer un objet arbre, défini par ses coordonnées x et y dans la forêt 
ainsi que son état (pour la partie automate cellulaire). Elle contient également des attributs pour
l'algorithme D* : g, rhs, key.
'''
class Tree:
    def __init__(self, x, y, state):
        self.x = x              # Coordonnée x de l'arbre dans la grille
        self.y = y              # Coordonnée y de l'arbre dans la grille
        self.state = state      # Etat de l'arbre : 0 arbre sain (contournable), 1 case en feu, 2 chemin accessible (inflammable)
        
    def __eq__(self, other):
        """
        Définit l'égalité entre deux arbres
        Retourne True si les coordonnées sont identiques
        Utilisé pour comparer deux arbres : tree1 == tree2
        """
        if other is None:
            return False
        return self.x == other.x and self.y == other.y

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
        return hash((self.x, self.y))
    
    def get_neighbors(self, forest):
        """
        Récupère les voisins accessibles de l'arbre
        Vérifie les 4 directions cardinales (haut, bas, gauche, droite)
        Args:
            forest: instance de Forest contenant tous les arbres
        Returns:
            Liste des arbres voisins existants dans la forêt
        """
        neighbors = []
        for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
            new_pos = (self.x + dx, self.y + dy)
            if new_pos in forest.trees:
                neighbors.append(forest.trees[new_pos])
        return neighbors


