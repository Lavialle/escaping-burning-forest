import unittest
from escaping_burning_forest.forest import Forest
from escaping_burning_forest.algorithms.astar import AStarPathFinder
from escaping_burning_forest.algorithms.dstar import DStarPathFinder
from escaping_burning_forest.algorithms.dijkstra import DijkstraPathFinder
from escaping_burning_forest.algorithms.bfs import BFSPathFinder

class TestPathFinding(unittest.TestCase):
    def setUp(self):
        # Grilles de test simples
        self.simple_grid = [
            "####",
            "#SE#",
            "####"
        ]
        self.fire_grid = [
            "#####",
            "#S.E#",
            "#...#",
            "##F##"
        ]
        self.blocked_grid = [
            "#####",
            "#S#E#",
            "#####"
        ]

    def test_path_exists(self):
        """Teste si un chemin est trouvé quand il existe"""
        forest = Forest(self.simple_grid)
        algorithms = [AStarPathFinder, DStarPathFinder, DijkstraPathFinder, BFSPathFinder]
        
        for algo in algorithms:
            with self.subTest(algorithm=algo.__name__):
                pathfinder = algo(forest)
                path = pathfinder.find_safe_path()
                self.assertIsNotNone(path, f"{algo.__name__} n'a pas trouvé de chemin")
                self.assertEqual(len(path), 2, f"Chemin incorrect pour {algo.__name__}")

    def test_blocked_path(self):
        """Teste quand aucun chemin n'existe"""
        forest = Forest(self.blocked_grid)
        algorithms = [AStarPathFinder, DStarPathFinder, DijkstraPathFinder, BFSPathFinder]
        
        for algo in algorithms:
            with self.subTest(algorithm=algo.__name__):
                pathfinder = algo(forest)
                path = pathfinder.find_safe_path()
                self.assertIsNone(path, f"{algo.__name__} a trouvé un chemin inexistant")

if __name__ == '__main__':
    unittest.main()