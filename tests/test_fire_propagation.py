import unittest
from escaping_burning_forest.forest import Forest
from escaping_burning_forest.tree import Tree

class TestFirePropagation(unittest.TestCase):
    def setUp(self):
        # Grille avec feu initial
        self.simple_fire_grid = [
            "#####",
            "#..F#",
            "#...#",
            "#####"
        ]
        
        # Grille avec plusieurs foyers
        self.multi_fire_grid = [
            "######",
            "#F..F#",
            "#....#",
            "######"
        ]

    def test_fire_spreads(self):
        """Teste si le feu se propage correctement"""
        forest = Forest(self.simple_fire_grid)
        initial_fire_pos = (1, 3)  # Position du F dans simple_fire_grid
        
        # Vérifie l'état initial
        self.assertEqual(forest.trees[initial_fire_pos].state, 1, "Le feu initial n'est pas correctement placé")
        
        # Propage le feu une fois
        new_fires = forest.spread_fire(simulate=True)
        
        # Vérifie que le feu s'est propagé aux cases adjacentes
        expected_fires = {(2, 3), (1, 2), (0, 3), (1, 4)}   
        self.assertEqual(new_fires, expected_fires, "Le feu ne s'est pas propagé correctement")

    def test_multiple_fire_sources(self):
        """Teste la propagation depuis plusieurs sources"""
        forest = Forest(self.multi_fire_grid)
        initial_fires = {(1, 1), (1, 4)}
        
        # Vérifie les positions initiales des feux
        for pos in initial_fires:
            self.assertEqual(forest.trees[pos].state, 1, "Feu initial manquant")
            
        # Propage le feu
        new_fires = forest.spread_fire(simulate=True)
        
        # Vérifie que les zones de propagation se chevauchent correctement
        expected_overlap = (1, 2)  # Position où les feux se rencontrent
        self.assertIn(expected_overlap, new_fires, "Les feux ne se propagent pas correctement ensemble")

    def test_fire_simulation(self):
        """Teste la simulation de propagation sans modifier l'état"""
        forest = Forest(self.simple_fire_grid)
        initial_state = {pos: tree.state for pos, tree in forest.trees.items()}
        
        # Simule la propagation
        new_fires = forest.spread_fire(simulate=True)
        
        # Vérifie que l'état n'a pas changé
        current_state = {pos: tree.state for pos, tree in forest.trees.items()}
        self.assertEqual(initial_state, current_state, "La simulation a modifié l'état de la forêt")

if __name__ == '__main__':
    unittest.main()