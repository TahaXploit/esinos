---
title: "esinos — Rapport de projet"
subtitle: "Simulation d'un mini-noyau en espace utilisateur"
author: "Taha Benkacem · Wiam Arbouch · Wijdane Outarja (TPF Section 2)"
date: "Décembre 2026"
---

# 1. Objectif

Ce projet consiste à simuler en espace utilisateur, et en Python, deux
sous-systèmes centraux d'un système d'exploitation : un **ordonnanceur de
processus** et un **gestionnaire de mémoire paginée**. Python a été choisi pour
nous permettre de concentrer l'effort sur la logique des algorithmes, sans
être parasités par la gestion mémoire manuelle qu'imposerait le C. Le projet
s'appuie sur les chapitres 4 (ordonnancement) et 9 (gestion mémoire) du cours
de M. Tougui, complétés par le manuel *Operating System Concepts* (Silberschatz)
pour les algorithmes de remplacement de pages non traités en cours.

# 2. Approche

## Architecture

Le projet est découpé en trois modules indépendants, orchestrés par un menu :

```
code/
├── menu.py          # menu interactif, point d'entrée
├── ordonnanceur.py  # FCFS, SJF, RR, Priority + Gantt
├── memoire.py       # translate, FIFO, LRU, Optimal, EAT
└── data/test.json   # jeu de test des processus
```

## Deux idées de conception

**Idée 1 : Séparer le calcul de l'affichage.** Toutes les fonctions
d'algorithmes renvoient une **structure de données** (liste de tranches
de Gantt, dictionnaire de métriques, nombre de défauts), jamais du texte.
L'affichage est confié à des fonctions dédiées (`gantt`, `report`,
`fifo_pas_a_pas`). Cela garantit qu'on peut réutiliser les résultats pour
les tests automatiques, les tableaux du rapport, et le menu interactif
sans jamais dupliquer le code.

**Idée 2 : Factoriser les algorithmes qui partagent une structure.** Les trois
algorithmes de remplacement de pages (FIFO, LRU, Optimal) suivent le même
squelette : parcourir la chaîne, vérifier la présence en mémoire, incrémenter
un compteur en cas de défaut, choisir une victime si la mémoire est pleine.
Seule la **règle de choix de la victime** change d'un algorithme à l'autre.
Cette observation nous a amenés à structurer les trois fonctions de la même
façon, en ne faisant varier que la logique d'éviction, ce qui facilite la
relecture et l'explication à l'oral.

## Représentation des données

| Notion | Type Python | Justification |
|---|---|---|
| Processus | `dataclass Process(pid, arrival, burst, priority)` | Lisible, immutable, sérialisable JSON |
| Diagramme de Gantt | `list[tuple[str, int, int]]` | Chaque tranche = (pid, début, fin) |
| File des prêts | `collections.deque` | Insertion/retrait en O(1) aux deux bouts |
| Table des pages | `dict[int, int]` | Accès direct par numéro de page |
| Mémoire physique | `deque` de numéros de pages | Permet FIFO et LRU avec les mêmes primitives |

# 3. Résultats

## 3.1 Ordonnancement

Jeu de test : 6 processus avec des arrivées décalées, pour exercer la gestion
des arrivées tardives et des moments d'inactivité du CPU.

| PID | Arrivée | Rafale | Priorité |
|---|---|---|---|
| P1 | 1  | 5 | 3 |
| P2 | 1  | 2 | 1 |
| P3 | 3  | 4 | 2 |
| P4 | 4  | 2 | 2 |
| P5 | 5  | 2 | 3 |
| P6 | 20 | 3 | 1 |

Comparaison des quatre algorithmes (attente moyenne, séjour moyen, réponse
moyenne, exprimés en unités de temps) :

| Algorithme     | Attente moyenne | Séjour moyen | Réponse moyenne |
|---|---|---|---|
| FCFS           | 4,50 | 7,50 | 4,50 |
| SJF            | 2,83 | 5,83 | 2,83 |
| Priority       | 3,67 | 6,67 | 3,67 |
| Round Robin (q=4) | 5,50 | 8,50 | 3,83 |

Lecture : **SJF minimise l'attente moyenne**, comme attendu théoriquement
(cm04, démonstration de la propriété d'optimalité). Round Robin pénalise
l'attente moyenne mais donne le temps de réponse le plus faible après SJF,
ce qui confirme son intérêt pour les systèmes interactifs. En FCFS et dans
les algorithmes non préemptifs en général, le temps de réponse **égale**
le temps d'attente : chaque processus ne s'exécute qu'une fois, en une seule
tranche.

## 3.2 Mémoire : traduction d'adresse

Validation de la fonction `translate` sur l'exemple canonique du cours
(cm09, diapo 36) : mémoire logique de 16 octets, pages de 4 octets,
table `{0:5, 1:6, 2:1, 3:2}`.

| Adresse logique | Page | Décalage | Cadre | Adresse physique |
|---|---|---|---|---|
|  0 | 0 | 0 | 5 | 20 |
|  5 | 1 | 1 | 6 | 25 |
|  9 | 2 | 1 | 1 |  5 |
| 14 | 3 | 2 | 2 | 10 |
| 20 | 5 | 0 | — | défaut de page |

Les quatre premières lignes correspondent exactement aux valeurs du cours.
La cinquième adresse (page 5, hors table) illustre la gestion du cas d'erreur.

## 3.3 Mémoire : remplacement de pages

Chaîne de référence utilisée (celle du manuel Silberschatz) :
`7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`, avec 3 cadres disponibles.

| Algorithme | Nombre de défauts | Lecture |
|---|---|---|
| FIFO    | **15** | Simple à implémenter, mais insensible à la fréquence d'accès. |
| LRU     | **12** | Utilise l'historique récent : plus efficace, mais plus coûteux à maintenir. |
| Optimal | **9**  | Référence théorique (non implémentable en vrai, car il nécessite de connaître le futur). |

Ces valeurs sont les chiffres canoniques du manuel. Elles servent de test de
non-régression : si notre code ne retrouve pas exactement 15 / 12 / 9, c'est
qu'une erreur s'est glissée quelque part.

## 3.4 EAT

Avec les hypothèses du cours (accès mémoire = 10 ns, TLB miss = 20 ns) :

| Taux de succès du TLB | EAT       | Ralentissement par rapport à l'accès direct |
|---|---|---|
| 50 %  | 15,00 ns  | +50 %  |
| 80 %  | 12,00 ns  | +20 %  |
| 90 %  | 11,00 ns  | +10 %  |
| 99 %  | 10,10 ns  | +1 %   |

À 99 % de succès du TLB, le surcoût de la pagination devient négligeable.
C'est ce qui rend la pagination acceptable en pratique.

# 4. Difficultés rencontrées

## 4.1 La convention Round Robin

Lorsqu'un processus arrive **exactement** à l'instant où un quantum expire,
qui passe en premier dans la file : le nouvel arrivant ou le processus préempté ?
Le cours ne tranche pas (tous ses exemples supposent une arrivée à t = 0).

Notre choix : **le nouvel arrivant est placé avant le processus préempté**. En
pratique, cela se traduit par un deuxième appel à la fonction `admit()` **après**
l'exécution d'une tranche mais **avant** de remettre le processus en queue.
Cette convention est la plus répandue dans la littérature et elle correspond
à l'intuition selon laquelle un processus préempté « rend » le CPU avant que
la file ne soit réévaluée.

## 4.2 Le temps de réponse en Round Robin

Première implémentation (erronée) : `t_reponse = proc.arrival`. Cela
renvoyait zéro pour tout processus arrivant à t = 0, et plus généralement
ignorait complètement la timeline.

Correction : `t_reponse = slices[0][0] - proc.arrival`, où `slices[0][0]` est
l'instant de début de la **première tranche** du processus dans le Gantt. Cette
formulation est robuste aux algorithmes préemptifs où un processus peut
s'exécuter en plusieurs morceaux.

## 4.3 L'algorithme Optimal

Contrairement à FIFO et LRU qui n'ont besoin que de l'historique, Optimal doit
**regarder le futur** de la chaîne de références. Nous avons utilisé la tranche
`references[i+1:]` pour représenter le futur, et une fonction `distance(p)`
locale qui renvoie `float("inf")` pour une page qui ne resservira plus.

Le choix de la victime se fait alors en une ligne grâce à `max(memoire,
key=distance)`. Cette formulation réutilise la même mécanique
« `max(collection, key=fonction)` » qu'on avait rencontrée dans
l'ordonnanceur (`min(ready, key=key)` pour SJF), ce qui montre la cohérence
du langage Python pour ce type d'algorithmes gloutons.

# 5. Liens avec le cours

| Notion                              | Cours        | Fonction / fichier      |
|---|---|---|
| États d'un processus, PCB           | cm04         | `dataclass Process`     |
| File des prêts                      | cm04         | `deque` dans `round_robin` |
| FCFS                                | cm04         | `fcfs()`                |
| SJF (non préemptif)                 | cm04         | `sjf()`                 |
| Round Robin                         | cm04         | `round_robin()`         |
| Priority Scheduling                 | cm04         | `priority()`            |
| Diagramme de Gantt, temps moyens    | cm04         | `gantt()`, `metrics()`  |
| Pages, cadres, table des pages      | cm09         | `translate()`           |
| Adresse logique → physique          | cm09 §3      | `translate()`           |
| Défaut de page                      | cm09 §5      | cas `cadre is None`     |
| FIFO (remplacement)                 | hors cours   | `fifo()`                |
| LRU (remplacement)                  | hors cours   | `lru()`                 |
| Optimal / Belady                    | hors cours   | `optimal()`             |
| TLB et EAT                          | cm09 §4      | `eat()`                 |

Les algorithmes de remplacement de pages n'étant pas détaillés dans les cours
magistraux, leur implémentation s'appuie sur le chapitre 10 du manuel
*Operating System Concepts* (Silberschatz, Galvin, Gagne), auquel le
professeur fait référence pour ses figures.

# 6. Limites et pistes d'amélioration

- **Une seule rafale CPU par processus.** Un vrai processus alterne rafales
  CPU et rafales d'E/S ; nous n'avons pas modélisé les files d'attente de
  blocage.
- **Pas de simulation du changement de contexte.** Dans nos simulations,
  les bascules sont instantanées. Un vrai Round Robin paierait un coût de
  contexte à chaque quantum.
- **TLB simplifié.** Nous calculons l'EAT à partir d'un taux de succès fixe,
  sans simuler explicitement le remplissage et le vidage (ASID) du TLB.
- **Pas d'allocation dynamique.** La mémoire physique a une taille fixe,
  connue au démarrage ; nous ne gérons pas les stratégies d'allocation
  (Buddy, First/Best/Next Fit) vues en cm09.
- **Bonus système de fichiers.** Prévu par le sujet mais non implémenté dans
  cette version faute de temps.

# 7. Références

1. I. Tougui, *Supports de cours cm04 et cm09*, UIR, 2026.
2. A. Silberschatz, P. Galvin, G. Gagne, *Operating System Concepts*,
   10e édition, Wiley, 2018, chapitres 5 (CPU Scheduling), 9 (Main Memory)
   et 10 (Virtual Memory).
