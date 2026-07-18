'''
Ce module contient le script principal pour lancer la simulation de la recherche de chemin automatique.
Il utilise la classe Forest pour gérer la grille et les arbres, et essaie de trouver un chemin sûr de S à E en évitant le feu.
La fonction try_new_exit sert à tester les différentes sorties de la grille, ce n'est pas idéal mais dans le temps imparti c'est ce que j'ai pu faire.
Le script prend en charge les arguments de la ligne de commande pour spécifier le fichier de grille et l'algorithme à utiliser.
'''
import sys
import time

from .forest import Forest
from .error_handler import ErrorHandler

def try_next_exit(forest, grid_content, path_string="", algorithm="dstar"):
    """
    Essaie de trouver un chemin vers la sortie courante.
    Args:
        forest: Instance de Forest
        grid_content: Grille initiale
        path_string: Chemin déjà parcouru
        algorithm: Algorithme à utiliser ("dstar", "astar", "dijkstra" ou "bfs")
        
    Returns:
        tuple: (forest, path, path_string) si un chemin est trouvé
               (None, None, None) si aucune sortie n'est accessible
    """
    # Vérifie si S est bloqué (vérification locale rapide)
    if forest.is_start_blocked():
        print("S est complètement entouré (bloqué par les murs)")
        return None, None, None
    
    path = forest.find_path(algorithm=algorithm)
    
    if not path:  # Pas de chemin trouvé
        print(f"La sortie {forest.exits[0]} n'est pas accessible.")
        if len(forest.exits) > 1:
            forest.sort_exits_by_distance()
            forest.exits.pop(0)  # Essaie la sortie suivante
            return forest, None, ""
        else:
            print("Plus aucune sortie n'est accessible")
            return None, None, None

    current_exit = forest.exits[0]
    
# Vérifie si F est adjacent à E
    exit_neighbors = forest.trees[current_exit].get_neighbors(forest)
    has_fire_neighbor = any(n.state == 1 for n in exit_neighbors)
    
    # Si S est adjacent à E et F aussi, la sortie va brûler avant qu'on puisse l'atteindre
    if has_fire_neighbor:
        print(f"La sortie {current_exit} va brûler avant qu'on puisse l'atteindre")
        if len(forest.exits) > 1:
            # On retire la sortie actuelle avant de créer la nouvelle forêt
            forest.exits.pop(0)
            if forest.exits:  # S'il reste des sorties
                new_forest = Forest(grid_content)
                new_forest.exits = forest.exits.copy()  # On copie les sorties restantes
                return new_forest, None, path_string
            else:
                print("Plus aucune sortie accessible")
                return None, None, None 

    return forest, path, path_string

def main():
    # Vérifie les arguments de la grille
    try:
        
        textgrid, algorithm = ErrorHandler.check_arguments(sys.argv)
        grid_content = ErrorHandler.read_grid_file(textgrid)
        grid_content = ErrorHandler.check_grid_size(grid_content)
        grid_content = ErrorHandler.check_grid_content(grid_content)    

    except (ValueError, FileNotFoundError) as e:
        print(e)
        ErrorHandler.print_help()
        sys.exit(1)

    # Création de la forêt
    forest = Forest(grid_content)

    forest.display_forest()
    forest.sort_exits_by_distance()
    print(f"Sorties triées par distance : {forest.exits}")
    #Initialisation de la variable path_string, qui contiendra le chemin parcouru pour rallier S à E, sous réserve d'existence
    path_string = ""

    # Vérifie s'il y a du feu dans la grille initiale
    has_fire = any(tree.state == 1 for tree in forest.trees.values())

    while True:
        # print(f"\nRecherche d'un chemin sûr avec {algorithm}...\n")
        forest, path, path_string = try_next_exit(forest, grid_content, path_string, algorithm)
        
        if not forest:
            sys.exit(1)

        if not path:  # Pas de chemin pour cette sortie, mais d'autres à tester
            if not forest.exits:  # Vérifie s'il reste des sorties
                print("Toutes les sorties ont été testées sans succès")
                sys.exit(1)
            continue

        # Déplace S d'une case vers E
        if len(path) > 1:
            current_pos = path[0]
            next_pos = path[1]
            reached_goal, direction = forest.move_to_next_position(current_pos, next_pos)
            path_string += direction
            
            if reached_goal:
                print(f"S a atteint la sortie E de coordonnées {forest.exits[0]} !")
                print(f"Chemin parcouru : {path_string}")
                # forest.display_forest()
                break

        if has_fire:  # Ne propage le feu que s'il y en a
            fire_spread = forest.spread_fire()
            # forest.display_forest()
            if not fire_spread:
                break
            # print("\nSpreading fire...\n")
            # time.sleep(0.5)

if __name__ == "__main__":
    main()
