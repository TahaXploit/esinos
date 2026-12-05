# esinos — Mini-noyau simulé

Projet semestriel du module **Systèmes d'Exploitation** (S3, cycle ingénieur Génie Informatique, UIR).
Professeur : Ilias Tougui.

Simulation en espace utilisateur d'un système d'exploitation, écrite en **Python**. Le projet
reproduit en logiciel le fonctionnement de deux sous-systèmes centraux d'un noyau :
un **ordonnanceur de processus** et un **gestionnaire de mémoire paginée**.

---

## Équipe syscall

- Taha Benkacem
- Wiam Arbouch
- Wijdane Outarja

---

## Fonctionnalités

### 1. Ordonnanceur (`ordonnanceur.py`)
- **FCFS** (First Come, First Served)
- **SJF** (Shortest Job First)
- **Round Robin** avec quantum paramétrable
- **Priority Scheduling** (petit numéro = haute priorité)
- Diagramme de Gantt en mode texte
- Calcul par processus : temps de **séjour**, **attente** et **réponse**
- Moyennes globales sur l'ensemble des processus
- Lecture du jeu de test depuis un fichier JSON

### 2. Gestionnaire de mémoire (`memoire.py`)
- **Traduction** d'une adresse logique en adresse physique via une table des pages
- Algorithmes de **remplacement de pages** :
  - **FIFO** (First In, First Out)
  - **LRU** (Least Recently Used)
  - **Optimal** (algorithme de Belady)
- **FIFO pas à pas** : affichage de l'état de la mémoire à chaque référence,
  utilisé pour la démo en soutenance
- **EAT** (Effective Access Time) à partir du taux de succès du TLB

### 3. Menu intégré (`menu.py`)
Interface interactive qui permet de lancer chaque démo depuis le terminal.

---

## Structure du dépôt

```
esinos/
├── README.md
├── report.pdf
├── demo.mp4
└── code/
    ├── menu.py             # Menu interactif, point d'entrée
    ├── ordonnanceur.py     # Algorithmes d'ordonnancement
    ├── memoire.py          # Pagination et remplacement de pages
    └── data/
        └── test.json       # Jeu de test des processus
```

---

## Prérequis

- **Python 3.8 ou plus récent**
- Aucune bibliothèque externe (uniquement la bibliothèque standard)

Vérifier la version :
```bash
python3 --version
```

---

## Installation

```bash
git clone https://github.com/TahaXploit/esinos.git
cd esinos
```

---

## Utilisation

### Mode interactif (recommandé)

Lancer le menu intégré depuis le dossier `code/` :

```bash
cd code
python3 menu.py
```

Choix proposés :
```
1. Ordonnancement   → exécute FCFS, SJF, Priority, puis RR avec quantum au choix
2. Memoire          → sous-menu :
                        1. Traduction d'une adresse logique
                        2. Comparaison FIFO / LRU / Optimal
                        3. FIFO pas a pas (demo soutenance)
0. Quitter
```

### Mode direct (sans menu)

Chaque module peut être lancé seul, auquel cas il affiche un jeu de démonstration :

```bash
python3 ordonnanceur.py
python3 memoire.py
```

---

## Format du jeu de test

Le fichier `code/data/test.json` contient la liste des processus utilisés par l'ordonnanceur.
Chaque processus est un objet avec quatre champs :

```json
[
  {"pid": "P1", "arrival": 1, "burst": 5, "priority": 3},
  {"pid": "P2", "arrival": 1, "burst": 2, "priority": 1},
  {"pid": "P3", "arrival": 3, "burst": 4, "priority": 2},
  {"pid": "P4", "arrival": 4, "burst": 2, "priority": 2},
  {"pid": "P5", "arrival": 5, "burst": 2, "priority": 3},
  {"pid": "P6", "arrival": 20, "burst": 3, "priority": 1}
]
```

- **pid** : identifiant du processus
- **arrival** : instant d'arrivée dans la file des prêts
- **burst** : durée de la rafale CPU
- **priority** : priorité (petit numéro = haute priorité)

Pour tester avec un autre jeu, modifier `test.json`. Aucune recompilation nécessaire.

---

## Exemple de sortie

### Ordonnanceur — FCFS sur le jeu de test

```
=== FCFS ===
| -- | P1 | P2 | P3 | P4 | P5 | -- | P6 |
0    1    6    8    12   14   16   20   23

PID      Fin  Sejour  Attente  Reponse
P1         6       5        0        0
P2         8       7        5        5
P3        12       9        5        5
P4        14      10        8        8
P5        16      11        9        9
P6        23       3        0        0
Attente moyenne : 4.50  Sejour moyen : 7.50  Reponse moyenne : 4.50
```

### Mémoire — Comparaison sur la chaîne du manuel

Chaîne : `7 0 1 2 0 3 0 4 2 3 0 3 2 1 2 0 1 7 0 1`, **3 cadres**.

| Algorithme | Nombre de défauts |
|---|---|
| FIFO    | **15** |
| LRU     | **12** |
| Optimal | **9**  |

Ces valeurs correspondent à celles du manuel *Operating System Concepts*
(Silberschatz, Galvin, Gagne).

---

## Choix de conception

1. **Python plutôt que C.** Le sujet laisse le choix. Python nous a permis de nous
   concentrer sur la logique des algorithmes, qui est le vrai sujet du projet,
   et non sur la gestion mémoire du langage lui-même.

2. **Séparation calcul / affichage.** Les fonctions d'algorithmes renvoient des
   structures de données (listes de tranches, nombres de défauts). L'affichage est
   fait par des fonctions séparées (`gantt`, `report`, `fifo_pas_a_pas`). Cela permet
   de réutiliser les résultats pour les tests et le rapport sans redondance de code.

3. **Convention Round Robin.** Quand un processus arrive exactement à l'instant
   où un quantum expire, nous avons choisi que **le nouvel arrivant passe avant le
   processus préempté**. C'est la convention la plus répandue en pratique.

4. **Convention de priorité.** Comme dans le cours (cm04), **un petit numéro
   correspond à une haute priorité** (0 est plus prioritaire que 3).

5. **Convention de temps pour l'EAT.** Nous suivons la formule du cours (cm09,
   diapo 56) : accès mémoire = 10 ns, temps de recherche TLB négligé.
   Formule : `EAT = h × 10 + (1 − h) × 20`.

---


## Limites et pistes d'amélioration

- Un seul CPU simulé (pas de multicœur).
- Une seule rafale CPU par processus (pas d'alternance avec E/S).
- Les changements de contexte sont supposés instantanés.
- Le gestionnaire mémoire ne simule pas la gestion complète du TLB
  avec ASID (seule la formule de l'EAT est fournie).
- Le bonus « système de fichiers simulé » n'est pas implémenté dans cette version.

---

## Références

- I. Tougui, *Supports de cours cm04 et cm09*, UIR, 2026.
- A. Silberschatz, P. Galvin, G. Gagne, *Operating System Concepts*,
  10th edition, Wiley, 2018.

---

## Licence

Code académique, distribué dans le cadre du projet semestriel du module
Systèmes d'Exploitation à l'UIR. Libre à des fins pédagogiques. 
