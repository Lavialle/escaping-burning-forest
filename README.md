# Python Forest Fire Escape Path Finder

## Description
Implémentation d'un algorithme de recherche du plus court chemin pour trouver des routes d'évacuation sûres dans une forêt en feu, représentée par un automate cellulaire. Le programme trouve le chemin optimal d'une position de départ `S` vers une sortie `E` disponible tout en évitant le feu `F` et les arbres `#`. Le programme renvoie un string `UDLR` de la suite de mouvements à réaliser pour qu'une personne située en `S`, puisse rejoindre une sortie `E`, tout en propageant le feu `F`, au cours du temps.

## Fonctionnalités
- Simulation de la propagation du feu avec un automate cellulaire implémenté dans la classe `Forest`
- Quatre algorithmes de pathfinding dont l'utilisation peut varier en fonction du but recherché :
  - [Breadth-First Search](algorithms/bfs.py) : Garantit le chemin avec le moins d'étapes, approche greedy consommatrice de mémoire, peu adapté pour les grands graphes ;
  - [Dijkstra](algorithms/dijkstra.py) : Garantit le plus court chemin en termes de coût total, plus adapté si on ajoute des coûts variables, équivalent à A* avec une heuristique nulle ;
  - [A*](algorithms/astar.py) : Utilise une heuristique pour guider la recherche, performances dépendantes de la taille de la grille ;
  - [D* Lite](algorithms/dstar.py) : Optimisé pour les environnements dynamiques (probabilistes et pas seulement déterministes), stable sur de grandes grilles ;
- Visualisation en temps réel
- Tests unitaires et benchmarks

## Installation
Prérequis :
- Python 3.8 ou supérieur
- pip

1. Télécharger le dossier test5 et se rendre dans le répertoire : 
```sh
cd path/to/the/file/test5
```
2. Installer les dépendances à l'aide de la commande `pip` :
```bash
pip install -r requirements.txt
```
## Instructions d'utilisation
Dans le répertoire test5, exécuter le script python à l'aide de la commande suivante, en précisant éventuellement l'algorithme souhaité pour la recherche de plus court chemin (D* Lite par défaut):
```bash
python autotraj.py <path/to/grid.txt> [algorithme]
```
### Arguments
- `path/to/grid.txt` : Chemin vers le fichier de grille (requis)
- `algorithme` : Algorithme à utiliser (défaut: dstar)
  - `bfs` : Complexité temporelle en O(|V| + |E|)
    - Plus simple à implémenter
    - Explore niveau par niveau
    - Mémoire : O(|V|) pour stocker la file
  - `dijkstra` : Complexité temporelle en O((|V| + |E|) log |V|)
    - Garantit le plus court chemin
    - Adapté aux graphes pondérés
    - Mémoire : O(|V|) pour la file de priorité
  - `astar` : Complexité temporelle en O(b^d) où b=facteur de branchement, d=profondeur
    - Plus efficace que Dijkstra avec une bonne heuristique
    - Dépend fortement de la qualité de l'heuristique
    - Mémoire : O(b^d) dans le pire cas
  - `dstar` : Complexité temporelle en O(k log k) où k=nombre de noeuds affectés
    - Optimal pour environnements dynamiques
    - Réutilise les calculs précédents
    - Mémoire : O(|V|) pour stocker les états
    
où |V| = nombre de nœuds (cases accessibles)

   |E| = nombre d'arêtes (connexions entre cases, ici 4|V| max)

## Format de la grille
La grille doit être un fichier texte contenant :
- `#` : Arbres
- `.` : Chemin libre
- `S` : Position de départ (exactement une)
- `E` : Sortie(s)
- `F` : Source(s) de feu (pas obligatoire)

Exemple de grille :
```plaintext
####################
#............#.....#
#............#.....#
#.........#######..#
#......E.....#F....#
#.............#....#
#.............#....#
######........######
#...S.........#....#
#...........#.#....#
#........###########
#...........#......#
######......#......#
#...........#......#
#..................#
#..................#
#..................#
#..................#
#E.......#######...#
####################
```

## Structure du projet
### Arborescence
```
test5/
├── autotraj.py             # Programme principal
├── forest.py               # Classe Forest et propagation du feu
├── pathfinder.py           # Classe abstraite et algorithmes de pathfinding
├── tree.py                 # Classe Tree pour les cellules
├── error_handler.py        # Validation des entrées
├── algorithms/             # Répertoire qui contient les implémentations en classe filles des algorithmes.
    ├── astar.py 
    ├── bfs.py
    ├── dijkstra.py
    └── dstar.py
├── grids/              # Grilles de test
    ├── grid1.txt
    ├── grid2.txt
    └── ...
├── test_pathfinding.py         # Module de tests pour déterminer si un chemin est trouvé par les algorithmes.
├── test_fire_propagation.py    # Module de tests pour la propagation du feu.
└── benchmark_algos.py          # Benchmark pour estimer les performances des différents algotihmes.   
```
### Diagramme de classes

```mermaid
classDiagram
    class Forest {
        +grid: List[str]
        +trees: Dict[(int,int), Tree]
        +start_pos: Tuple[int,int]
        +exits: List[Tuple[int,int]]
        +__init__(grid: List[str])
        +generate_forest(forest: List[str])
        +spread_fire(simulate: bool): Union[bool, Set]
        +sort_exits_by_distance()
        +find_path(algorithm: str): List[Tuple]
        +move_to_next_position(current: Tuple, next: Tuple): Tuple[bool,str]
        +display_forest()
    }

    class Tree {
        +x: int
        +y: int
        +state: int
        +__init__(x: int, y: int, state: int)
        +get_neighbors(forest: Forest): List[Tree]
    }

    class PathFinder {
        <<abstract>>
        +forest: Forest
        +start_pos: Tuple[int,int]
        +exits: List[Tuple]
        +__init__(forest: Forest)
        +find_safe_path()*: List[Tuple]
        +manhattan_distance(pos1: Tuple, pos2: Tuple): int
        +will_burn(pos: Tuple, time: int): bool
    }

    class DStarNode {
        +tree: Tree
        +g: float
        +rhs: float
        +__init__(tree: Tree)
        +__lt__(other: DStarNode): bool
        +is_consistent(): bool
    }


    class DStarPathFinder {
        +states: Dict[Tuple, DStarNode]
        +queue: List[DStarNode]
        +goal: DStarNode
        +initialize_states()
        +calculate_key(state: DStarNode): Tuple
        +heuristic(state: DStarNode): float
        +get_walkable_neighbors(state: DStarNode): List[DStarNode]
    }

    class AStarPathFinder {
        +find_safe_path(): List[Tuple]
        -_reconstruct_path(came_from: Dict, current: Tuple): List
    }

    class DijkstraPathFinder {
        +find_safe_path(): List[Tuple]
        -_construct_path(previous: Dict, end: Tuple): List
    }

    class BFSPathFinder {
        +find_safe_path(): List[Tuple]
    }

    Forest *-- Tree : contains
    Forest --> PathFinder : uses
    PathFinder <|-- DStarPathFinder : extends
    PathFinder <|-- AStarPathFinder : extends
    PathFinder <|-- DijkstraPathFinder : extends
    PathFinder <|-- BFSPathFinder : extends
    DStarPathFinder --> DStarNode : uses
    DStarNode --> Tree : references
```

#### Relations principales :

1. **Forest - Tree** : Composition
   - Une Forest contient plusieurs Trees
   - Chaque Tree appartient à une Forest

2. **Forest - PathFinder** : Utilisation
   - Forest utilise un PathFinder pour trouver les chemins
   - Le PathFinder est instancié selon l'algorithme choisi

3. **PathFinder - Algorithmes** : Héritage
   - Classe abstraite PathFinder définit l'interface
   - Chaque algorithme implémente sa propre logique

#### Points clés de l'architecture :

- **Pattern Template Method** avec PathFinder
- **Pattern Strategy** pour les différents algorithmes
- **Encapsulation** des états dans Tree
- **Séparation des responsabilités** entre les classes

### Plan de séquencement
```mermaid
sequenceDiagram
    participant Main
    participant Forêt
    participant PathFinder
    participant Agent
    participant Feu
    
    Main->>Forêt: Lecture grille [S,E,F]
    activate Forêt
    Forêt-->>Main: Validation structure
    deactivate Forêt

    Main->>PathFinder: Init D* Lite
    Main->>Feu: Init propagation

    loop Tant que (¬victoire ∧ ¬défaite)
        Main->>PathFinder: Sélection sortie E
        activate PathFinder
        PathFinder->>PathFinder: Recherche chemin S→E
        PathFinder-->>Main: Chemin trouvé/impossible
        deactivate PathFinder

        alt Chemin trouvé
            Main->>Agent: Déplacement vers E
            Agent-->>Main: Position(x,y)
        end

        Main->>Feu: Propagation F
        activate Feu
        Feu->>Forêt: MAJ cellules [F]
        Feu-->>Main: Nouvelle config
        deactivate Feu

        Main->>Main: Check conditions
        note over Main: • Position(Agent) ∈ F ?<br>• Position(Agent) = E ?<br>• ∄ chemin → E ?
    end

    Main->>Main: Résultat(Sauvé/Mort)
```
## Validation et tests 

### Tests unitaires
Le projet comprend deux modules de tests principaux :

1. **Test des algorithmes de pathfinding** ([`test_pathfinding.py`](test_pathfinding.py))
- Vérifie le fonctionnement des 4 algorithmes (BFS, Dijkstra, A*, D* Lite)
- Teste les cas simples (chemin direct)
- Teste les cas sans solution
```bash
python -m unittest test_pathfinding.py -v
```
2. **Test de la propagation du feu**([`test_fire_propagation.py`](test_fire_propagation.py))
- Vérifie la propagation basique du feu
- Vérifie la propagation depuis plusieurs sources
- Teste le mode simulation
```bash
python -m unittest test_fire_propagation.py -v
```
### Benchmarks de performance
Le module ([benchmark_algos.py](benchmark_algos.py)) permet de comparer les performances des différents algorithmes :
- Mesure du temps d'exécution
- Comparaison de la longueur des chemins trouvés
### Validation des entrées
La classe `ErrorHandler` vérifie :

- Format du fichier grille
- Présence d'une position de départ unique (S)
- Au moins une sortie (E)
- Dimensions cohérentes de la grille
- Caractères autorisés (#, ., S, E, F)

## Crédits
J'ai utilisé l'IA sur ce projet entre autres pour générer les tests, résoudre les problèmes liés au SOLID, même s'il en reste. Il serait nécessaire d'y passer plus de temps afin d'avoir un code plus modulable, notamment avec la fonction `try_new_exit` qui n'est pas pleinement satisfaisante.
Pour comprendre la différence entre BFS, Dijkstra et A*, j'ai regardé cette [vidéo](https://www.youtube.com/watch?v=JcYyO14F6KY). Pour comprendre l'intérêt de D* Lite, j'ai regardé ces papiers : [LPA*](https://idm-lab.org/bib/abstracts/papers/nips2001.pdf) et [D* Lite](https://idm-lab.org/bib/abstracts/papers/aaai02b.pdf), mais j'aurais eu besoin de temps en plus pour en saisir toutes les subtilités.

## Licence
Ce projet est sous licence MIT. Voir le fichier [licence](/LICENCES/MIT.md) pour plus de détails.

## Contributeur
Ange Lavialle