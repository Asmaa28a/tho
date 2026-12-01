
# ==========================================
# 1. CLASSE TACHE
# ==========================================

class Tache:
    def __init__(self, nom, p, r, d, w):
        self.nom = nom
        self.p = p
        self.r = r
        self.d = d
        self.w = w

        self.c = 0
        self.f = 0
        self.l = 0
        self.t = 0
        self.u = 0

# ==========================================
# 2. FONCTIONS DE CALCUL
# ==========================================

def calculer_ordonnancement(taches):

    temps = 0

    for tache in taches:

        debut = max(temps, tache.r)

        tache.c = debut + tache.p

        temps = tache.c

        tache.f = tache.c - tache.r

        tache.l = tache.c - tache.d

        tache.t = max(tache.l, 0)

        tache.u = 1 if tache.c > tache.d else 0

def calculer_criteres(taches):

    n = len(taches)

    somme_poids = sum(t.w for t in taches)

    Cmax = max(t.c for t in taches)

    F = sum(t.f for t in taches) / n

    Lmax = max(t.l for t in taches)

    NT = sum(t.u for t in taches)

    C = sum(t.c for t in taches) / n

    Fw = sum(t.w * t.f for t in taches) / somme_poids

    Cw = sum(t.w * t.c for t in taches) / somme_poids

    Fmax = max(t.f for t in taches)

    Tmax = max(t.t for t in taches)

    L = sum(t.l for t in taches) / n

    Lw = sum(t.w * t.l for t in taches) / somme_poids

    T = sum(t.t for t in taches) / n

    Tw = sum(t.w * t.t for t in taches) / somme_poids

    return {
        "Cmax": Cmax,
        "F": F,
        "Lmax": Lmax,
        "NT": NT,
        "C": C,
        "Fw": Fw,
        "Cw": Cw,
        "Fmax": Fmax,
        "Tmax": Tmax,
        "L": L,
        "Lw": Lw,
        "T": T,
        "Tw": Tw
    }

# ==========================================
# 3. CLASSE ORDONNANCEMENT (POO)
# ==========================================

class Ordonnancement:

    def __init__(self):
        self.taches = []

    def ajouter_tache(self, tache):
        self.taches.append(tache)

    def executer(self):

        calculer_ordonnancement(self.taches)

        return calculer_criteres(self.taches)

    def afficher_resultats(self, criteres):

        print("\n========== RESULTATS DES TACHES ==========")

        print("Tache | P | R | D | W | C | F | L | T | U")

        for t in self.taches:

            print(
                f"{t.nom:5} | {t.p:2} | {t.r:2} | "
                f"{t.d:2} | {t.w:2} | {t.c:2} | "
                f"{t.f:2} | {t.l:2} | {t.t:2} | {t.u:2}"
            )

        print("\n========== CRITERES D'OPTIMALITE ==========")

        for nom, valeur in criteres.items():
            print(f"{nom} = {valeur:.2f}")

# ==========================================
# 4. MAIN
# ==========================================

def main():

    print("===== PROGRAMME D'ORDONNANCEMENT =====")

    n = int(input("Donner le nombre de taches : "))

    while n <= 0:
        print("Le nombre doit etre positif.")
        n = int(input("Donner le nombre de taches : "))

    ord = Ordonnancement()

    for i in range(n):

        print(f"\n--- Tache T{i+1} ---")

        p = float(input("Temps de traitement p : "))
        r = float(input("Date de disponibilite r : "))
        d = float(input("Date echue d : "))
        w = float(input("Poids w : "))

        if p <= 0 or r < 0 or w <= 0:
            print("Valeurs invalides. Recommencer cette tache.")
            continue

        tache = Tache(f"T{i+1}", p, r, d, w)

        ord.ajouter_tache(tache)

    if len(ord.taches) != n:
        print("Toutes les taches n'ont pas ete saisies.")
        return

    criteres = ord.executer()

    ord.afficher_resultats(criteres)

# ==========================================
# EXECUTION DU PROGRAMME
# ==========================================

if __name__ == "__main__":
    main()