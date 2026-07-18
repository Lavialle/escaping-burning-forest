"""
Cette classe a pour but de gérer les erreurs lors de la saisie des arguments en ligne de commande,
elle s'occupe également de la lecture du fichier de grille.
L'utilisation de méthodes statiques permet
de ne pas instancier la classe ErrorHandler pour l'utiliser.
"""

import os

ALGORITHMS = ["bfs", "astar", "dstar", "dijkstra"]


class ErrorHandler:
    @staticmethod
    def print_help() -> None:
        print("Usage:")
        print("------------------------------------------------------")
        print("autotraj <path_to_grid.txt> [algorithm]")
        print(f"with algorithm in {ALGORITHMS}")
        print("------------------------------------------------------")

    @staticmethod
    def check_arguments(args: list[str]) -> tuple[str, str]:
        """
        Valide les arguments de la ligne de commande
        Returns:
            (chemin vers le fichier de grille, algorithme)
        """
        if len(args) < 2:
            raise ValueError(
                "Expected at least one argument: <path_to_grid.txt> (Optional: [algorithm])"
            )

        textgrid = args[1]

        if not textgrid.endswith(".txt"):
            raise ValueError("The file must be a .txt file")

        if not os.path.isfile(textgrid):
            raise FileNotFoundError(f"File not found: {textgrid}")

        if len(args) == 3 and args[2] not in ALGORITHMS:
            raise ValueError(f"Algorithm must be one of {ALGORITHMS}")

        algorithm = args[2] if len(args) == 3 else "dstar"

        if len(args) > 3:
            raise ValueError("Expected maximum 2 arguments: <path_to_grid.txt> [algorithm]")

        return textgrid, algorithm

    @staticmethod
    def read_grid_file(filepath: str) -> list[str]:
        """Lit le fichier de grille"""
        with open(filepath, encoding="utf-8") as f:
            return f.read().splitlines()

    @staticmethod
    def check_grid_size(grid_content: list[str]) -> list[str]:
        """Vérifie que la grille est rectangle et non vide"""
        if len(grid_content) == 0:
            raise ValueError("Empty grid")
        width = len(grid_content[0])
        for line in grid_content:
            if len(line) != width:
                raise ValueError("Inconsistent grid width, grid rows must have the same length")
        return grid_content

    @staticmethod
    def check_grid_content(grid_content: list[str]) -> list[str]:
        """Vérifie que la grille contient les caractères autorisés"""
        valid_chars = {"#", ".", "S", "E", "F"}
        s_count = 0
        e_count = 0
        for line in grid_content:
            for char in line:
                if char not in valid_chars:
                    raise ValueError(f"Invalid character in grid: {char}")
                if char == "S":
                    s_count += 1
                if char == "E":
                    e_count += 1
        if s_count == 0:
            raise ValueError("No starting position (S) found in grid")
        elif s_count > 1:
            raise ValueError("Multiple starting positions (S) found in grid")
        elif e_count == 0:
            raise ValueError("No goal position (E) found in grid")
        return grid_content
