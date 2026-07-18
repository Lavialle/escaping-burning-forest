# Feuille de route — feu probabiliste et planification sous risque

État au 2026-07-18. Étapes déjà réalisées :

- ✅ **Étape 1** — file de priorité D* à suppression paresseuse (l'ancien `list.remove` +
  `heapify` était O(n) par mise à jour, comportement quadratique mesuré).
- ✅ **Étape 4** — D* Lite persistant entre les ticks (resynchronisation par diff, offset
  `k_m`, heuristique des clés orientée start). Sur 200×200 : ~12 ms/tick de replan contre
  ~21 ms pour un A* à neuf.
- ✅ **Étape 6** — benchmark par épisode (`uv run benchmark`) : coût d'amorçage vs régime
  établi, comptage des expansions D*, verdict de rentabilité vs A*.

Étapes restantes, dans l'ordre de dépendance : **2 → 3 → 5**. L'étape 2 rend le monde
jouable, la 3 le rend incertain (et fournit l'appareil statistique), la 5 transforme
« éviter le feu » en « tarifer le risque ».

---

## Étape 2 — Générateur de grilles (`gridgen`)

### Décision bloquante : l'inflammabilité des murs

Constat mesuré : avec le modèle actuel (le feu traverse les murs à la vitesse de l'agent),
**0/20 grilles aléatoires 20×20 sont solvables** — les obstacles ralentissent l'agent sans
jamais arrêter le feu, donc le feu gagne presque toujours la course vers la sortie.

Options :

- **(a) Murs ininflammables** : `spread_fire` n'enflamme que les cases `state == 2`. Le feu
  contourne, les murs deviennent des protections, les instances deviennent stratégiques.
  ⚠️ Le précalcul `fire_times` de `PathFinder` doit suivre la même règle (BFS qui ne
  traverse plus les murs), sinon les planificateurs raisonnent sur une autre physique que
  la simulation.
- **(b) Délai de combustion** : un mur brûle en k ticks. Plus riche, mais `fire_times`
  devient un Dijkstra pondéré.

**Recommandation : (a)**, exposé comme `Forest(grid, walls_flammable=True)` — défaut =
comportement actuel, donc zéro rupture (`test_fire_spreads` attend explicitement qu'un mur
s'enflamme). Le générateur et le Monte Carlo passeront `False`. (b) reste une extension du
même paramètre.

### Génération et solvabilité

- Obstacles uniformes i.i.d. à densité `d` + **rejection sampling** : on génère, on vérifie
  avec BFS fire-aware (exact en déterministe) qu'un chemin sûr existe, on rejette sinon.
  Correct jusqu'à `d ≈ 0.35` ; prévoir `max_attempts` avec erreur explicite.
- **Biais du survivant** : le rejet conditionne la distribution des grilles — on ne
  benchmarke que les instances « survivantes ». Sans conséquence pour comparer des algos
  (ils voient les mêmes grilles), mais le générateur doit **reporter son taux
  d'acceptation**.
- Paramètres : `width, height, obstacle_density, n_fires, n_exits, seed`,
  `min_start_exit_distance` (éviter les instances triviales), politique de placement du feu
  (`uniform`, ou `between` près du chemin direct S→E pour des instances difficiles).

### API et tests

```python
@dataclass(frozen=True)
class GridSpec:
    width: int
    height: int
    obstacle_density: float = 0.25
    n_fires: int = 1
    n_exits: int = 1
    seed: int = 0

def generate_grid(spec: GridSpec, max_attempts: int = 200) -> list[str]
```

Module `gridgen.py` + entrée CLI `gridgen`. Tests de propriété sur ~20 seeds : la grille
passe les checks d'`ErrorHandler`, est solvable, et même seed → même grille octet pour
octet.

---

## Étape 3 — Feu probabiliste + harnais Monte Carlo

### Modèle

Par tick, chaque case en feu enflamme chaque voisine inflammable **indépendamment avec
probabilité p** (Bernoulli par arête). `p=1` redonne exactement le déterministe (test de
régression gratuit) ; k voisines en feu ⇒ ignition en `1-(1-p)^k` sans code supplémentaire.
Extensions hors scope mais compatibles : vent (p directionnel), extinction (état « brûlé »).

**Discipline RNG** : générateur injecté, jamais global — `Forest(grid, fire_prob=1.0,
rng=random.Random(seed))`. Chaque épisode a son seed, chaque résultat est loggé avec.

### Impact sur les planificateurs

`fire_times` n'est plus exact. Trois postures :

1. **Réactif** : planifier sur l'état courant, replanifier chaque tick — régime natif de
   D* Lite, baseline gratuite.
2. **Arrivée espérée** : `fire_time ≈ dist_BFS / p`. Une division dans le précalcul, mais
   planifier sur l'espérance ignore la variance (l'agent meurt dans la queue de
   distribution).
3. **Quantile empirique** : le temps d'arrivée est un temps de premier passage sans forme
   fermée exploitable ; **K rollouts de feu pur** (~O(K·V), sans pathfinding) donnent la
   distribution empirique par case. On planifie sur le quantile α — le bouton d'aversion
   au risque.

**Recommandation** : 2 comme défaut trivial, 3 comme option sérieuse ; les rollouts sont
réutilisés tels quels par l'étape 5.

### Harnais Monte Carlo

```python
def run_monte_carlo(grid, algorithm, fire_prob, n_episodes, seed) -> MCStats
```

- Métriques : taux de survie **avec IC de Wilson** (pas l'approximation normale — n
  modeste, p proche des bords), distribution des longueurs, temps de planification/tick,
  expansions D*.
- **Common random numbers** : comparer les algorithmes sur les **mêmes réalisations du
  feu** (seed d'épisode partagé) et analyser les différences appariées. La variance
  inter-épisodes écrase l'écart inter-algos ; le CRN est l'équivalent de comparer deux
  stratégies sur les mêmes trajectoires de prix.
- CLI : étendre `benchmark` avec `--fire-prob` / `--episodes` (le harnais `run_episode` de
  l'étape 6 est la fondation — il prend juste un rng en plus), colonnes survie + IC.

### Tests

Déterminisme seedé ; `p=1` ≡ déterministe (régression) ; `p=0` ne propage jamais ; sanité
statistique sur agrégats seedés avec bornes larges — jamais d'assertion statistique sur un
tirage unique (recette des tests flaky).

---

## Étape 5 — Coûts de risque `-log(p_survie)`

### Idée

La survie d'un chemin est un **produit** de probabilités par case ; avec
`coût = -log(P(survie))`, maximiser la survie ⇔ minimiser une somme de coûts positifs ⇔
plus court chemin pondéré (transformation rendements multiplicatifs → log-rendements).
C'est le moment où Dijkstra cesse d'être redondant avec BFS.

### Modèle de coût

```
coût(arriver en v à l'instant t) = -log(P̂(v pas en feu à t)) + λ
```

- `P̂(v, t)` : table cases × horizon issue des rollouts de l'étape 3.
- **λ = coût fixe par pas, paramètre central** : λ→∞ redonne le plus court chemin, λ→0 la
  survie maximale (détours arbitraires). Comparer les algorithmes sur le **front de Pareto
  (survie, longueur)** paramétré par λ, pas sur un scalaire.

### Subtilité structurelle : graphe temps-étendu

Le coût dépend de l'instant d'arrivée ⇒ l'état de recherche est **`(pos, t)`** (DAG en t,
horizon `T_max` ≈ diamètre × marge, espace V×T traitable à nos tailles). A* reste
applicable avec l'heuristique admissible `λ·manhattan` (coûts ≥ 0 car P ≤ 1). C'est une
approximation de *stochastic shortest path*.

### Intégration

Ne pas surcharger les planificateurs existants — un nouveau planificateur `risk`
(Dijkstra temps-étendu, variante A* en option) enregistré dans `find_path` :

```python
class RiskModel:
    @classmethod
    def from_rollouts(cls, forest, fire_prob, n_rollouts, horizon, rng) -> "RiskModel"
    def survival(self, pos: Pos, t: int) -> float

RiskAwarePathFinder(forest, risk_model, step_cost=lambda_)
```

D* Lite reste réactif — le rendre risk-aware en temps-étendu est un sujet de recherche,
pas une étape de ce projet.

### Tests

λ énorme → longueur ≈ BFS ; modèle construit avec `p=1` → identique au `will_burn`
déterministe ; monotonie seedée (λ croissant ⇒ chemins plus courts, survie moindre en
moyenne). Test d'intégration final : sur un lot d'instances gridgen en feu probabiliste,
le planificateur risk-aware doit **dominer** les planificateurs binaires en survie à
longueur comparable (mesuré par le harnais de l'étape 3 avec CRN).

---

## Récapitulatif

| Étape | Produit | Dépend de | Effort estimé |
| --- | --- | --- | --- |
| 2 gridgen | grilles seedées solvables + décision murs | — | ~1 session |
| 3 feu probabiliste | monde stochastique + rollouts + Monte Carlo/CRN | 2 | 1–2 sessions |
| 5 coûts de risque | planificateur temps-étendu + front de Pareto | 3 | ~2 sessions |
