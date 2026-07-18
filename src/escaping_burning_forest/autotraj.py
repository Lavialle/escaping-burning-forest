"""
Ce module contient le script principal pour lancer la simulation de la recherche de chemin
automatique.
Il utilise la classe Forest pour gérer la grille et les arbres, et essaie de trouver un chemin
sûr de S à E en évitant le feu. Le script prend en charge les arguments de la ligne de commande
pour spécifier le fichier de grille et l'algorithme à utiliser.
"""

import sys

from .error_handler import ErrorHandler
from .forest import Forest

Pos = tuple[int, int]


def try_next_exit(forest: Forest, algorithm: str = "dstar") -> list[Pos] | None:
    """
    Cherche un chemin vers la sortie courante (forest.exits[0]).
    Returns:
        list: chemin trouvé
        []: sortie courante inaccessible, retirée de la liste, réessayer
        None: plus aucune sortie accessible, abandon
    """
    if forest.is_start_blocked():
        print("S est complètement entouré (bloqué par les murs)")
        return None

    path = forest.find_path(algorithm=algorithm)
    if path:
        return path

    print(f"La sortie {forest.exits[0]} n'est pas accessible.")
    forest.exits.pop(0)
    if not forest.exits:
        print("Plus aucune sortie n'est accessible")
        return None
    return []


def main() -> None:
    try:
        textgrid, algorithm = ErrorHandler.check_arguments(sys.argv)
        grid_content = ErrorHandler.read_grid_file(textgrid)
        grid_content = ErrorHandler.check_grid_size(grid_content)
        grid_content = ErrorHandler.check_grid_content(grid_content)

    except (ValueError, FileNotFoundError) as e:
        print(e)
        ErrorHandler.print_help()
        sys.exit(1)

    forest = Forest(grid_content)

    forest.display_forest()
    forest.sort_exits_by_distance()
    print(f"Sorties triées par distance : {forest.exits}")
    path_string = ""

    has_fire = any(tree.state == 1 for tree in forest.trees.values())

    while True:
        path = try_next_exit(forest, algorithm)

        if path is None:
            sys.exit(1)

        if not path:  # Sortie courante retirée, essaie la suivante
            continue

        reached_goal, direction = forest.move_to_next_position(path[0], path[1])
        path_string += direction

        if reached_goal:
            print(f"S a atteint la sortie E de coordonnées {forest.start_pos} !")
            print(f"Chemin parcouru : {path_string}")
            break

        if has_fire:
            forest.spread_fire()
            if forest.trees[forest.start_pos].state == 1:
                print("S a été rattrapé par le feu !")
                print(f"Chemin parcouru avant la mort : {path_string}")
                sys.exit(1)


if __name__ == "__main__":
    main()
