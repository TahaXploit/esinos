import ordonnanceur
import memoire


def demo_ordonnancement():
    procs = ordonnanceur.load_processes("data/test.json")

    print("\n=== FCFS ===")
    ordonnanceur.report(procs, ordonnanceur.fcfs(procs))

    print("\n=== SJF ===")
    ordonnanceur.report(procs, ordonnanceur.sjf(procs))

    print("\n=== PRIORITY ===")
    ordonnanceur.report(procs, ordonnanceur.priority(procs))

    quantum = int(input("\nQuantum pour RR (ex: 4) : "))
    print(f"\n=== RR q={quantum} ===")
    ordonnanceur.report(procs, ordonnanceur.round_robin(procs, quantum))
    
def demo_memoire():
    """Sous-menu de la partie memoire."""
    while True:
        print("\n--- MEMOIRE ---")
        print("1. Traduction d'adresse")
        print("2. Comparer FIFO / LRU / Optimal")
        print("3. FIFO pas a pas (demo soutenance)")
        print("0. Retour")

        choix = input("Votre choix : ").strip()

        if choix == "1":
            adresse = int(input("Adresse logique : "))
            taille_page = int(input("Taille de page : "))
            table = {0: 5, 1: 6, 2: 1, 3: 2}
            page, dec, cadre, phys = memoire.translate(adresse, taille_page, table)
            if cadre is None:
                print(f"Page {page} absente de la table (defaut de page).")
            else:
                print(f"Page {page}, decalage {dec}, cadre {cadre}, adresse physique {phys}")

        elif choix == "2":
            chaine = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
            nb = int(input("Nombre de cadres (ex: 3) : "))
            print(f"\nChaine : {chaine}")
            print(f"  FIFO    : {memoire.fifo(chaine, nb)} defauts")
            print(f"  LRU     : {memoire.lru(chaine, nb)} defauts")
            print(f"  Optimal : {memoire.optimal(chaine, nb)} defauts")

        elif choix == "3":
            chaine = [7, 0, 1, 2, 0, 3, 0, 4, 2, 3, 0, 3, 2, 1, 2, 0, 1, 7, 0, 1]
            nb = int(input("Nombre de cadres (ex: 3) : "))
            memoire.fifo_pas_a_pas(chaine, nb)

        elif choix == "0":
            return

        else:
            print("Choix invalide.")


def menu_principal():
    """Boucle principale du menu."""
    while True:
        print("\n" + "=" * 30)
        print("        ESINOS")
        print("=" * 30)
        print("1. Ordonnancement")
        print("2. Memoire")
        print("0. Quitter")
        print("-" * 30)

        choix = input("Votre choix : ").strip()

        if choix == "1":
            demo_ordonnancement()
        elif choix == "2":
            demo_memoire()
        elif choix == "0":
            print("Au revoir.")
            break
        else:
            print("Choix invalide, recommencez.")


if __name__ == "__main__":
    menu_principal()
