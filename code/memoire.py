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

print(fifo([7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1], 3))
