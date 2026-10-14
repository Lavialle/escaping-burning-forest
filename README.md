# Python Forest Fire Escape Path Finder

## Description
Implémentation d'un algorithme de recherche du plus court chemin pour trouver des routes d'évacuation sûres dans une forêt en feu, représentée par un automate cellulaire. Le programme trouve le chemin optimal d'une position de départ `S` vers une sortie `E` disponible tout en évitant le feu `F` et les arbres `#`. Le programme renvoie un string `UDLR` de la suite de mouvements à réaliser pour qu'une personne située en `S`, puisse rejoindre une sortie `E`, tout en propageant le feu `F`, au cours du temps.

## Fonctionnalités
- Simulation de la propagation du feu avec un automate cellulaire implémenté dans la classe `Forest`
- Quatre algorithmes de pathfinding dont l'utilisation peut varier en fonction du but recherché :
  - [Breadth-First Search](src/escaping_burning_forest/algorithms/bfs.py) : Garantit le chemin avec le moins d'étapes, approche greedy consommatrice de mémoire, peu adapté pour les grands graphes ;
  - [Dijkstra](src/escaping_burning_forest/algorithms/dijkstra.py) : Garantit le plus court chemin en termes de coût total, plus adapté si on ajoute des coûts variables, équivalent à A* avec une heuristique nulle ;
  - [A*](src/escaping_burning_forest/algorithms/astar.py) : Utilise une heuristique pour guider la recherche, performances dépendantes de la taille de la grille ;
  - [D* Lite](src/escaping_burning_forest/algorithms/dstar.py) : Optimisé pour les environnements dynamiques - l'instance persiste entre les ticks et replanifie incrémentalement (offset k_m, file de priorité à suppression paresseuse), seule la région affectée par les changements est retraitée ;
- Affichage de la grille initiale et sortie de la trajectoire au format `UDLR`
- Tests unitaires et benchmarks

## Installation
Prérequis :
- Python 3.10 ou supérieur
- [uv](https://docs.astral.sh/uv/)

```bash
git clone <repo> && cd escaping-burning-forest
uv sync
```
## Instructions d'utilisation
Exécuter la commande suivante, en précisant éventuellement l'algorithme souhaité pour la recherche de plus court chemin (D* Lite par défaut) :
```bash
uv run autotraj <path/to/grid.txt> [algorithme]
```
### Arguments
- `path/to/grid.txt` : Chemin vers le fichier de grille (requis)
- `algorithme` : Algorithme à utiliser (défaut: dstar)
  - `bfs` : Complexité temporelle en $\mathcal{O}(|V| + |E|)$
    - Plus simple à implémenter
    - Explore niveau par niveau
    - Mémoire : $\mathcal{O}(|V|)$ pour stocker la file
  - `dijkstra` : Complexité temporelle en $\mathcal{O}((|V| + |E|) \cdot \log |V|)$
    - Garantit le plus court chemin
    - Adapté aux graphes pondérés
    - Mémoire : $\mathcal{O}(|V|)$ pour la file de priorité
  - `astar` : Complexité temporelle en $\mathcal{O}(b^d)$ où $b$=facteur de branchement, $d$=profondeur
    - Plus efficace que Dijkstra avec une bonne heuristique
    - Dépend fortement de la qualité de l'heuristique
    - Mémoire : $\mathcal{O}(b^d)$ dans le pire cas
  - `dstar` : Complexité temporelle en $\mathcal{O}(k \cdot \log ~k)$ où $k$=nombre de noeuds affectés
    - Optimal pour environnements dynamiques
    - Réutilise les calculs précédents
    - Mémoire : $\mathcal{O}(|V|)$ pour stocker les états
    
où $|V|$ = nombre de nœuds (cases accessibles)

   $|E|$ = nombre d'arêtes (connexions entre cases, ici $4|V|$ max)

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
escaping-burning-forest/
├── pyproject.toml              # Métadonnées, dépendances (uv), config ruff/pytest
├── src/escaping_burning_forest/
│   ├── autotraj.py             # Programme principal (point d'entrée `autotraj`)
│   ├── forest.py               # Classe Forest et propagation du feu
│   ├── pathfinder.py           # Classe abstraite + temps d'arrivée du feu (BFS multi-source)
│   ├── tree.py                 # Classe Tree pour les cellules
│   ├── error_handler.py        # Validation des entrées
│   ├── benchmark_algos.py      # Benchmark des performances des algorithmes
│   └── algorithms/             # Implémentations en classes filles des algorithmes
│       ├── astar.py
│       ├── bfs.py
│       ├── dijkstra.py
│       └── dstar.py
├── grids/                      # Grilles d'exemple
│   ├── grid1.txt ... grid4.txt
│   └── test1.txt ... test5.txt
└── tests/                      # Suite pytest
    ├── test_dstar_incremental.py
    ├── test_fire_awareness.py
    ├── test_fire_propagation.py
    ├── test_pathfinding.py
    └── test_simulation.py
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
        +queue_key: Tuple
        +in_queue: bool
        +__init__(tree: Tree)
    }


    class DStarPathFinder {
        +states: Dict[Tuple, DStarNode]
        +queue: List[Tuple]
        +goal: DStarNode
        +k_m: float
        +expansions: int
        +calculate_key(node: DStarNode): Tuple
        +update_vertex(node: DStarNode)
        +compute_shortest_path()
        +get_walkable_neighbors(node: DStarNode): List[DStarNode]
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
La suite pytest couvre quatre axes :

1. **Pathfinding** ([`tests/test_pathfinding.py`](tests/test_pathfinding.py)) : les 4 algorithmes trouvent un chemin quand il existe, aucun sinon.
2. **Propagation du feu** ([`tests/test_fire_propagation.py`](tests/test_fire_propagation.py)) : propagation simple, multi-sources, mode simulation.
3. **Anticipation du feu** ([`tests/test_fire_awareness.py`](tests/test_fire_awareness.py)) : `will_burn` avance bien le feu dans le temps ; aucun algorithme ne propose un chemin passant par une case qui brûlera avant le passage de l'agent.
4. **Rejouabilité** ([`tests/test_simulation.py`](tests/test_simulation.py)) : la trajectoire `UDLR` produite est rejouée sur la grille d'origine avec propagation du feu — chaque pas doit être praticable au moment où il est joué et se terminer sur une sortie.
5. **D\* Lite incrémental** ([`tests/test_dstar_incremental.py`](tests/test_dstar_incremental.py)) : optimalité identique à BFS sur grilles aléatoires, cohérence du replan persistant avec un planificateur neuf, replans nettement moins coûteux que le plan initial, réinitialisation quand la sortie visée change.

```bash
uv run pytest
```
Lint et format :
```bash
uv run ruff check src tests && uv run ruff format --check src tests
```
### Benchmarks de performance
Le module ([benchmark_algos.py](src/escaping_burning_forest/benchmark_algos.py)) compare les algorithmes sous deux régimes :
1. **Coût d'amorçage (one-shot)** : une planification unique sur une forêt neuve — le régime où A* domine par construction, et où D* Lite paie son infrastructure sans l'amortir.
2. **Régime établi (épisode complet)** : la boucle réelle plan → pas → propagation → replanification jusqu'à la sortie ou la mort. D* Lite y persiste entre les ticks et ne retraite que la région affectée (expansions comptées et affichées) ; le verdict final donne le point de rentabilité vs A*.

```bash
uv run benchmark [grille] [--runs N]   # défaut : grids/grid4.txt, 5 runs
```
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
