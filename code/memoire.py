from collections import deque

def translate(adresse, taille_page, table):
    
    page = adresse // taille_page
    decalage = adresse % taille_page
    cadre = table.get(page)

    if cadre is None:
        adresse_physique = None
    else:
        adresse_physique = cadre * taille_page + decalage

    return (page, decalage, cadre, adresse_physique)

page, decalage, cadre, adresse_physique = translate(20, 4, {0:5, 1:6, 2:1, 3:2})
if cadre is None:
    print(f"Page {page} est absente de la table")
else:
    print(f"Adresse physique : {adresse_physique}")

def fifo(references, nb_cadres):

    memoire = deque()
    defauts = 0

    for page in references:
        if page in memoire:
            pass
        else:
            defauts += 1
            if len(memoire) == nb_cadres:
                memoire.popleft()
            memoire.append(page)

    return defauts

def lru(references, nb_cadres):

    memoire = deque()
    defauts = 0

    for page in references:
        if page in memoire:
            memoire.remove(page)
            memoire.append(page)
        else:
            defauts += 1
            if len(memoire) == nb_cadres:
                memoire.popleft()
            memoire.append(page)

    return defauts

def optimal(references, nb_cadres):
    memoire = deque()
    defauts = 0

    for i, page in enumerate(references):
        if page in memoire:
            pass
        else:
            defauts += 1
            if len(memoire) == nb_cadres:
                futur = references[i+1:]

                def distance(p):
                    if p in futur:
                        return futur.index(p)
                    else:
                        return float("inf")
                victime = max(memoire, key=distance)
                memoire.remove(victime)
            memoire.append(page)
    return defauts

def eat(taux_succes):
    return taux_succes * 10 + (1 - taux_succes) * 20

def fifo_pas_a_pas(references, nb_cadres):
    memoire = deque()
    defauts = 0

    print(f"\n=== FIFO pas a pas (nb_cadres = {nb_cadres}) ===")
    print(f"Chaine : {references}\n")
    print(f"{'Etape':<7}{'Page':<6}{'Memoire':<20}{'Defaut':<10}{'Victime':<10}")
    print("-" * 55)
    
    for i, page in enumerate(references, start=1):
        victime = ""
            
        if page in memoire:
            defaut = "hit"
        else:
            defaut = "miss"
            defauts += 1
            if len(memoire) == nb_cadres:
                victime = str(memoire[0])
                memoire.popleft()
            memoire.append(page)
            
        print(f"{i:<7}{page:<6}{str(list(memoire)):<20}{defaut:<10}{victime:<10}")
        
    print(f"\nTotal : {defauts} defauts de page sur {len(references)} references.\n")
    return defauts
    

chaine = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
print(f"\nChaine : {chaine}, 3 cadres")
print(f"  FIFO    : {fifo(chaine, 3)} defauts")
print(f"  LRU     : {lru(chaine, 3)} defauts")
print(f"  Optimal : {optimal(chaine, 3)} defauts")
print(f"  h = 80 % : EAT = {eat(0.80):.2f} ns")
print(f"  h = 99 % : EAT = {eat(0.99):.2f} ns")
fifo_pas_a_pas([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1], 3)
