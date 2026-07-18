'''
L'objectif de cette classe héritée de PathFinder est de trouver un chemin sûr de S à E en évitant le feu en utilisant
l'algorithme de Dijkstra.
'''
from ..pathfinder import PathFinder
from queue import PriorityQueue

class DijkstraPathFinder(PathFinder):
    def find_safe_path(self):
        """
        Implémentation de l'algorithme de Dijkstra avec prise en compte du feu.
        Returns:
            List[Tuple[int, int]]: Chemin trouvé ou None
        """
        # Initialisation
        distances = {self.start_pos: 0}  # Distance depuis le début
        previous = {self.start_pos: None}  # Nœud précédent pour reconstruire le chemin
        pq = PriorityQueue()
        pq.put((0, self.start_pos))  # (distance, position)
        visited = set()

        while not pq.empty():
            current_distance, current_pos = pq.get()
            
            # Si déjà visité, on passe
            if current_pos in visited:
                continue
                
            visited.add(current_pos)
            
            # Si on a atteint une sortie
            if current_pos in self.exits:
                return self._construct_path(previous, current_pos)
                
            # Explorer les voisins
            current_tree = self.forest.trees[current_pos]
            for neighbor in current_tree.get_neighbors(self.forest):
                next_pos = (neighbor.x, neighbor.y)
                
                # Vérifie si le voisin est accessible et ne brûlera pas
                if (neighbor.state == 2 and  # Case accessible
                    next_pos not in visited and
                    not self.will_burn(next_pos, distances[current_pos] + 1)):
                    
                    # Calcul de la nouvelle distance
                    new_distance = distances[current_pos] + 1
                    
                    # Si on trouve un meilleur chemin
                    if next_pos not in distances or new_distance < distances[next_pos]:
                        distances[next_pos] = new_distance
                        previous[next_pos] = current_pos
                        pq.put((new_distance, next_pos))
        
        return None
        
    def _construct_path(self, previous, end):
        """
        Reconstruit le chemin à partir des prédécesseurs.
        Args:
            previous: Dictionnaire des prédécesseurs
            end: Position finale
        Returns:
            List[Tuple[int, int]]: Chemin reconstruit
        """
        path = []
        current = end
        while current is not None:
            path.append(current)
            current = previous[current]
        return path[::-1]  # Inverse le chemin pour avoir début -> fin