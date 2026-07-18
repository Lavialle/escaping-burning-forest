'''
Cette classe abstraite définit l'interface commune pour tous les algorithmes de pathfinding. 
Elle contient une méthode abstraite find_safe_path() qui doit être implémentée par les classes filles. 
Elle contient également des méthodes utilitaires pour calculer la distance de Manhattan entre deux positions 
et connaître l'état (en feu ou sain) d'une case à un jusqu'à un instant donné.
'''

from abc import ABC, abstractmethod
from .forest import Forest

class PathFinder(ABC):
    def __init__(self, forest):
        self.forest = forest
        self.start_pos = forest.start_pos
        self.exits = forest.exits.copy()
    
    @abstractmethod
    def find_safe_path(self):
        """Interface commune pour tous les algorithmes de pathfinding"""
        pass
        
    def will_burn(self, pos, time):
        """Simule la propagation du feu"""
        temp_forest = Forest(self.forest.grid)
        for _ in range(time):
            next_fire = temp_forest.spread_fire(simulate=True)
            if pos in next_fire:
                return True
        return False
        
    def manhattan_distance(self, pos1, pos2):
        """Distance de Manhattan entre deux positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def fire_aware_heuristic(self, pos, goal, time):
        """
        Heuristique prenant en compte la proximité du feu
        Returns: coût estimé jusqu'au but avec pénalités de feu
        """
        base_distance = self.manhattan_distance(pos, goal)
        fire_penalty = 0
        
        # Vérifie chaque position voisine pour le danger
        for dx, dy in [(0,1), (1,0), (0,-1), (-1,0)]:
            check_pos = (pos[0] + dx, pos[1] + dy)
            if check_pos in self.forest.trees:
                # Pénalité croissante avec le temps
                for t in range(time, time + 3):
                    if self.will_burn(check_pos, t):
                        fire_penalty += 2 * (3 - (t - time))
                        break
                
        return base_distance + fire_penalty

    def danger_zone_heuristic(self, pos, goal, time):
        """
        Heuristique basée sur les zones de danger autour des feux, prenant en compte le temps
        Returns: coût estimé avec facteur de danger
        """
        base_distance = self.manhattan_distance(pos, goal)
        
        # Simule la propagation jusqu'au temps donné
        temp_forest = Forest(self.forest.grid)
        future_fires = set()
        for t in range(time):
            new_fires = temp_forest.spread_fire(simulate=True)
            future_fires.update(new_fires)
        
        if not future_fires:
            return base_distance
            
        # Distance au feu futur le plus proche
        min_fire_distance = min(self.manhattan_distance(pos, fire) 
                            for fire in future_fires)
        
        danger_factor = max(0, 5 - min_fire_distance)
        return base_distance * (1 + danger_factor * 0.5)
    
    def temporal_heuristic(self, pos, exit_pos, time):
        """Heuristique basée sur le temps et la propagation"""
        distance = self.manhattan_distance(pos, exit_pos)
        
        # Simule la propagation future
        future_fires = set()
        temp_forest = Forest(self.forest.grid)
        for t in range(time, time + distance):
            new_fires = temp_forest.spread_fire(simulate=True)
            future_fires.update(new_fires)
        
        # Compte les cases sûres sur le chemin direct
        safe_path = True
        current = pos
        while current != exit_pos:
            dx = 1 if exit_pos[0] > current[0] else -1 if exit_pos[0] < current[0] else 0
            dy = 1 if exit_pos[1] > current[1] else -1 if exit_pos[1] < current[1] else 0
            current = (current[0] + dx, current[1] + dy)
            
            if current in future_fires:
                safe_path = False
                break
                
        return distance * (2 if not safe_path else 1)
    
    def convert_path_to_directions(self, path):
        """
        Convertit un chemin en séquence de directions (U: Up, D: Down, L: Left, R: Right).
        Args:
            path: Liste de tuples (x,y) représentant le chemin
        Returns:
            str: Chaîne de caractères représentant les directions
        """
        if not path or len(path) < 2:
            return ""
            
        directions = []
        for i in range(len(path) - 1):
            current = path[i]
            next_pos = path[i + 1]
            
            # Calcul de la direction
            dx = next_pos[0] - current[0]
            dy = next_pos[1] - current[1]
            
            if dx == -1:
                directions.append('U')
            elif dx == 1:
                directions.append('D')
            elif dy == -1:
                directions.append('L')
            elif dy == 1:
                directions.append('R')
                
        return "".join(directions)