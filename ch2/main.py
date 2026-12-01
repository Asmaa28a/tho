"""
THOR - Chapitre 2 : Ordonnancement sur une seule machine
Programme interactif en Python 3 avec POO.

Les algorithmes suivent les pseudo-codes des trois documents fournis.
Les méthodes explicitement heuristiques restent présentées comme telles.
"""

from dataclasses import dataclass
from typing import Optional
import math


@dataclass
class Tache:
    nom: str
    p: int
    r: int = 0
    d: Optional[int] = None
    w: int = 1
    q: int = 0

    def __post_init__(self):
        if self.p <= 0:
            raise ValueError("Le temps de traitement p doit être strictement positif.")
        if self.r < 0:
            raise ValueError("La date de disponibilité r doit être positive ou nulle.")
        if self.w <= 0:
            raise ValueError("Le poids w doit être strictement positif.")
        if self.q < 0:
            raise ValueError("Le temps de livraison q doit être positif ou nul.")


class Saisie:
    """Centralise les saisies clavier et vérifie les valeurs."""

    @staticmethod
    def entier(message, minimum=None):
        while True:
            try:
                valeur = int(input(message))
                if minimum is not None and valeur < minimum:
                    print(f"Erreur : entrez un entier supérieur ou égal à {minimum}.")
                    continue
                return valeur
            except ValueError:
                print("Entrée invalide : veuillez saisir un nombre entier.")

    @staticmethod
    def oui_non(message):
        while True:
            valeur = input(message + " (o/n) : ").strip().lower()
            if valeur in ("o", "oui"):
                return True
            if valeur in ("n", "non"):
                return False
            print("Répondez par o ou n.")

    @staticmethod
    def taches(champs):
        """
        champs est une liste de codes parmi p, r, d, w, q.
        Le nom de chaque tâche est créé automatiquement : T1, T2, ...
        """
        n = Saisie.entier("Nombre de tâches : ", 1)
        resultat = []
        for i in range(1, n + 1):
            print(f"\n--- Saisie de T{i} ---")
            valeurs = {}
            for champ in champs:
                libelles = {
                    "p": "Temps de traitement p",
                    "r": "Date de disponibilité r",
                    "d": "Date échue / date limite d",
                    "w": "Poids w",
                    "q": "Temps de livraison q",
                }
                minimum = 1 if champ in ("p", "w") else 0
                valeurs[champ] = Saisie.entier(f"{libelles[champ]} : ", minimum)
            resultat.append(Tache(
                nom=f"T{i}",
                p=valeurs.get("p", 1),
                r=valeurs.get("r", 0),
                d=valeurs.get("d"),
                w=valeurs.get("w", 1),
                q=valeurs.get("q", 0),
            ))
        return resultat


class Ordonnanceur:
    """Contient les algorithmes d'ordonnancement étudiés dans les documents."""

    @staticmethod
    def calculer(sequence, temps_initial=0, avec_disponibilites=False):
        """Calcule les dates de début et de fin d'une séquence donnée."""
        t = temps_initial
        lignes = []
        for tâche in sequence:
            debut = max(t, tâche.r) if avec_disponibilites else t
            fin = debut + tâche.p
            lignes.append({
                "tache": tâche.nom,
                "debut": debut,
                "fin": fin,
                "retard": (fin - tâche.d) if tâche.d is not None else None,
            })
            t = fin
        return lignes

    @staticmethod
    def cmax_simple(taches):
        # 1||Cmax : ordre d'entrée, sans temps mort.
        lignes = Ordonnanceur.calculer(taches)
        return lignes, sum(t.p for t in taches)

    @staticmethod
    def cmax_dates_disponibilite(taches):
        # 1|ri|Cmax : ordre croissant des dates de disponibilité.
        sequence = sorted(taches, key=lambda x: (x.r, x.nom))
        lignes = Ordonnanceur.calculer(sequence, avec_disponibilites=True)
        return sequence, lignes, max(x["fin"] for x in lignes)

    @staticmethod
    def spt(taches):
        sequence = sorted(taches, key=lambda x: (x.p, x.nom))
        lignes = Ordonnanceur.calculer(sequence)
        c = sum(x["fin"] for x in lignes) / len(lignes)
        return sequence, lignes, c

    @staticmethod
    def wspt(taches):
        # WSPT : ordre croissant de p_i / w_i.
        sequence = sorted(taches, key=lambda x: (x.p / x.w, x.nom))
        lignes = Ordonnanceur.calculer(sequence)
        somme_poids = sum(x.w for x in sequence)
        cw = sum(
            ligne["fin"] * next(t.w for t in sequence if t.nom == ligne["tache"])
            for ligne in lignes
        ) / somme_poids
        return sequence, lignes, cw

    @staticmethod
    def edd(taches):
        # EDD : ordre croissant des dates échues.
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date échue d.")
        sequence = sorted(taches, key=lambda x: (x.d, x.nom))
        lignes = Ordonnanceur.calculer(sequence)
        lmax = max(l["fin"] - next(t.d for t in sequence if t.nom == l["tache"])
                   for l in lignes)
        tmax = max(0, lmax)
        return sequence, lignes, lmax, tmax

    @staticmethod
    def lmax_avec_disponibilites_cas_particuliers(taches, cas):
        # 1|ri|Lmax : le support donne trois cas polynomiaux particuliers.
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date échue d.")
        if cas == 1:
            # Toutes les dates de disponibilité sont identiques : règle EDD.
            if len({x.r for x in taches}) != 1:
                raise ValueError("Pour ce cas, toutes les dates r_i doivent être égales.")
            sequence = sorted(taches, key=lambda x: (x.d, x.nom))
        elif cas == 2:
            # Toutes les dates échues sont identiques : ordre croissant des r_i.
            if len({x.d for x in taches}) != 1:
                raise ValueError("Pour ce cas, toutes les dates d_i doivent être égales.")
            sequence = sorted(taches, key=lambda x: (x.r, x.nom))
        elif cas == 3:
            # Tous les temps de traitement valent 1 : EDD parmi les tâches disponibles.
            if any(x.p != 1 for x in taches):
                raise ValueError("Pour ce cas, tous les temps p_i doivent être égaux à 1.")
            restantes = list(taches)
            sequence = []
            temps = min(x.r for x in restantes)
            while restantes:
                disponibles = [x for x in restantes if x.r <= temps]
                if not disponibles:
                    temps = min(x.r for x in restantes)
                    disponibles = [x for x in restantes if x.r <= temps]
                choisi = min(disponibles, key=lambda x: (x.d, x.nom))
                sequence.append(choisi)
                restantes.remove(choisi)
                temps += choisi.p
        else:
            raise ValueError("Cas invalide.")
        lignes = Ordonnanceur.calculer(sequence, avec_disponibilites=True)
        lmax = max(l["fin"] - next(x.d for x in sequence if x.nom == l["tache"])
                   for l in lignes)
        return sequence, lignes, lmax

    @staticmethod
    def precedence_ri_unitaire_cmax(taches, arcs):
        # 1|prec, p_i=1, r_i|Cmax : ordre topologique, propagation des r_i,
        # puis construction de blocs sans temps mort.
        if any(x.p != 1 for x in taches):
            raise ValueError("Cet algorithme exige p_i = 1 pour toutes les tâches.")
        ordre, _, succ = Ordonnanceur.topologique(taches, arcs)
        dictionnaire = {x.nom: x for x in taches}
        r_modifie = {x.nom: x.r for x in taches}
        for nom in ordre:
            for suivant in succ[nom]:
                r_modifie[suivant] = max(r_modifie[suivant], r_modifie[nom] + 1)
        sequence = sorted(taches, key=lambda x: (r_modifie[x.nom], x.nom))
        lignes = []
        blocs = []
        temps = sequence[0].r if sequence else 0
        for tâche in sequence:
            release = r_modifie[tâche.nom]
            if release > temps:
                blocs.append({"debut": temps, "fin": release, "taches": []})
                temps = release
            debut, fin = temps, temps + 1
            lignes.append({"tache": tâche.nom, "debut": debut, "fin": fin,
                           "retard": None, "r_modifie": release})
            if not blocs or blocs[-1]["fin"] != debut or not blocs[-1]["taches"]:
                blocs.append({"debut": debut, "fin": fin, "taches": [tâche.nom]})
            else:
                blocs[-1]["fin"] = fin
                blocs[-1]["taches"].append(tâche.nom)
            temps = fin
        return sequence, lignes, temps, r_modifie, blocs

    @staticmethod
    def moore(taches):
        # 1//U : algorithme de Moore-Hodgson.
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date échue d.")
        tries = sorted(taches, key=lambda x: (x.d, x.nom))
        retenues = []
        temps = 0
        retardees = []
        for tâche in tries:
            retenues.append(tâche)
            temps += tâche.p
            if temps > tâche.d:
                plus_longue = max(retenues, key=lambda x: (x.p, x.nom))
                retenues.remove(plus_longue)
                temps -= plus_longue.p
                retardees.append(plus_longue)

        retenues.sort(key=lambda x: (x.d, x.nom))
        retardees.sort(key=lambda x: x.nom)
        sequence = retenues + retardees
        lignes = Ordonnanceur.calculer(sequence)
        nb_retard = len(retardees)
        return sequence, lignes, nb_retard, nb_retard / len(taches), retardees

    @staticmethod
    def heuristique_ri_c(taches):
        # Heuristique 1|ri|C du support : choisir la tâche disponible de plus courte durée.
        restantes = list(taches)
        sequence = []
        t = min(x.r for x in restantes)
        disponibles = [x for x in restantes if x.r <= t]
        while restantes:
            if not disponibles:
                t = min(x.r for x in restantes)
                disponibles = [x for x in restantes if x.r <= t]
            tâche = min(disponibles, key=lambda x: (x.p, x.nom))
            sequence.append(tâche)
            restantes.remove(tâche)
            disponibles.remove(tâche)
            t = max(t + tâche.p, min((x.r for x in restantes if x not in disponibles),
                                     default=0))
            disponibles.extend(x for x in restantes
                               if x.r <= t and x not in disponibles)
        lignes = Ordonnanceur.calculer(sequence, avec_disponibilites=True)
        moyenne = sum(x["fin"] for x in lignes) / len(lignes)
        return sequence, lignes, moyenne

    @staticmethod
    def setup_heuristique(taches, matrice):
        # Heuristique 1|set-up|Cmax : arc initial minimal puis plus proche successeur.
        if len(taches) < 2:
            sequence = list(taches)
            lignes = Ordonnanceur.calculer(sequence)
            return sequence, lignes, sequence[0].p

        noms = [x.nom for x in taches]
        paires = [(matrice[a][b], a, b) for a in noms for b in noms if a != b]
        cout_initial, premier, deuxieme = min(paires)
        sequence = [next(x for x in taches if x.nom == premier),
                    next(x for x in taches if x.nom == deuxieme)]
        restantes = [x for x in taches if x.nom not in (premier, deuxieme)]
        couts = [cout_initial]
        courant = deuxieme
        while restantes:
            suivant = min(restantes, key=lambda x: (matrice[courant][x.nom], x.nom))
            couts.append(matrice[courant][suivant.nom])
            sequence.append(suivant)
            restantes.remove(suivant)
            courant = suivant.nom

        t = 0
        lignes = []
        for i, tâche in enumerate(sequence):
            debut = t
            fin = debut + tâche.p
            lignes.append({"tache": tâche.nom, "debut": debut, "fin": fin,
                           "retard": None,
                           "setup_avant": 0 if i == 0 else couts[i - 1]})
            t = fin
            if i < len(couts):
                t += couts[i]
        return sequence, lignes, t

    @staticmethod
    def schrage_livraison(taches):
        # Heuristique de Schrage non préemptive : parmi les tâches disponibles,
        # sélectionner celle dont le temps de livraison q est maximal.
        restantes = list(taches)
        t = min(x.r for x in restantes)
        sequence = []
        lignes = []
        while restantes:
            disponibles = [x for x in restantes if x.r <= t]
            if not disponibles:
                t = min(x.r for x in restantes)
                disponibles = [x for x in restantes if x.r <= t]
            tâche = max(disponibles, key=lambda x: (x.q, -x.r, x.nom))
            debut = t
            fin = debut + tâche.p
            sequence.append(tâche)
            lignes.append({"tache": tâche.nom, "debut": debut, "fin": fin,
                           "retard": None, "livraison": tâche.q,
                           "fin_livraison": fin + tâche.q})
            t = fin
            restantes.remove(tâche)
        cmax = max(l["fin_livraison"] for l in lignes)
        return sequence, lignes, cmax

    @staticmethod
    def topologique(taches, arcs):
        # Kahn : arcs (prédécesseur, successeur).
        noms = {x.nom for x in taches}
        pred = {nom: set() for nom in noms}
        succ = {nom: set() for nom in noms}
        for a, b in arcs:
            if a not in noms or b not in noms:
                raise ValueError(f"Arc invalide : {a} -> {b}.")
            if a == b:
                raise ValueError("Une tâche ne peut pas être son propre prédécesseur.")
            succ[a].add(b)
            pred[b].add(a)
        disponibles = sorted([n for n in noms if not pred[n]])
        ordre = []
        while disponibles:
            courant = disponibles.pop(0)
            ordre.append(courant)
            for v in sorted(succ[courant]):
                pred[v].remove(courant)
                if not pred[v] and v not in ordre and v not in disponibles:
                    disponibles.append(v)
                    disponibles.sort()
        if len(ordre) != len(noms):
            raise ValueError("Le graphe contient un circuit : aucun ordre topologique.")
        return ordre, pred, succ

    @staticmethod
    def precedence_cmax(taches, arcs):
        ordre, _, _ = Ordonnanceur.topologique(taches, arcs)
        dictionnaire = {x.nom: x for x in taches}
        sequence = [dictionnaire[n] for n in ordre]
        lignes = Ordonnanceur.calculer(sequence)
        return sequence, lignes, sum(x.p for x in sequence)

    @staticmethod
    def precedence_lmax(taches, arcs):
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date échue d.")
        ordre, pred, succ = Ordonnanceur.topologique(taches, arcs)
        dstar = {x.nom: x.d for x in taches}
        # Propagation en ordre topologique inverse : d*_i = min(d_i, d*_j des successeurs).
        for nom in reversed(ordre):
            for suivant in succ[nom]:
                dstar[nom] = min(dstar[nom], dstar[suivant])
        restantes = {x.nom for x in taches}
        dictionnaire = {x.nom: x for x in taches}
        sequence = []
        while restantes:
            disponibles = [n for n in restantes
                           if all(p not in restantes for p in pred[n])]
            choisi = min(disponibles, key=lambda n: (dstar[n], n))
            sequence.append(dictionnaire[choisi])
            restantes.remove(choisi)
        lignes = Ordonnanceur.calculer(sequence)
        lmax = max(l["fin"] - dictionnaire[l["tache"]].d for l in lignes)
        return sequence, lignes, dstar, lmax

    @staticmethod
    def dates_limites_exact(taches):
        # Recherche exhaustive en profondeur : 1|ri, d_tilde_i|Cmax.
        # Une tâche est rejetée dès que sa date de fin dépasse sa date limite.
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date limite d.")
        meilleur = None
        noeuds = 0

        def explorer(restantes, temps, sequence, lignes):
            nonlocal meilleur, noeuds
            noeuds += 1
            if not restantes:
                cmax = max((x["fin"] for x in lignes), default=0)
                if meilleur is None or cmax < meilleur[0]:
                    meilleur = (cmax, sequence[:], lignes[:])
                return
            if meilleur is not None and temps >= meilleur[0]:
                return
            candidats = sorted(restantes, key=lambda x: (x.r, x.d, x.nom))
            for tâche in candidats:
                debut = max(temps, tâche.r)
                fin = debut + tâche.p
                if fin <= tâche.d:
                    explorer(
                        [x for x in restantes if x != tâche],
                        fin,
                        sequence + [tâche],
                        lignes + [{"tache": tâche.nom, "debut": debut, "fin": fin,
                                   "retard": fin - tâche.d}]
                    )

        explorer(list(taches), 0, [], [])
        if meilleur is None:
            return None, [], None, noeuds
        return meilleur[1], meilleur[2], meilleur[0], noeuds

    @staticmethod
    def precedence_u_heuristique(taches, arcs):
        # Heuristique du support pour 1|prec|U : parmi les tâches sans prédécesseur,
        # choisir celle dont la date échue est la plus petite.
        if any(x.d is None for x in taches):
            raise ValueError("Chaque tâche doit avoir une date échue d.")
        _, pred, _ = Ordonnanceur.topologique(taches, arcs)
        restantes = {x.nom for x in taches}
        dictionnaire = {x.nom: x for x in taches}
        sequence, lignes = [], []
        t = 0
        nb_retard = 0
        while restantes:
            disponibles = [n for n in restantes
                           if all(p not in restantes for p in pred[n])]
            choisi = min(disponibles, key=lambda n: (dictionnaire[n].d, n))
            tâche = dictionnaire[choisi]
            debut, fin = t, t + tâche.p
            en_retard = fin > tâche.d
            nb_retard += int(en_retard)
            sequence.append(tâche)
            lignes.append({"tache": tâche.nom, "debut": debut, "fin": fin,
                           "retard": fin - tâche.d, "en_retard": en_retard})
            t = fin
            restantes.remove(choisi)
        return sequence, lignes, nb_retard, nb_retard / len(taches)


class Application:
    def afficher_resultats(self, sequence, lignes):
        print("\n" + "=" * 67)
        print("RÉSULTAT DE L'ORDONNANCEMENT")
        print("=" * 67)
        print("Ordre :", " -> ".join(x.nom for x in sequence))
        print("-" * 67)
        print(f"{'Tâche':<10}{'Début':>12}{'Fin':>12}{'Retard':>12}")
        print("-" * 67)
        for ligne in lignes:
            retard = "-" if ligne.get("retard") is None else str(ligne["retard"])
            print(f"{ligne['tache']:<10}{ligne['debut']:>12}"
                  f"{ligne['fin']:>12}{retard:>12}")
        print("=" * 67)

    def saisir_arcs(self, taches):
        noms = {x.nom for x in taches}
        print("\nSaisissez les contraintes de précédence sous la forme T1 T2")
        print("(T1 doit être exécutée avant T2).")
        print("Laissez le premier champ vide pour terminer.")
        arcs = []
        while True:
            ligne = input("Arc (prédécesseur successeur) : ").strip()
            if not ligne:
                break
            morceaux = ligne.split()
            if len(morceaux) != 2 or morceaux[0] not in noms or morceaux[1] not in noms:
                print("Format invalide. Exemple : T1 T3")
                continue
            arcs.append((morceaux[0], morceaux[1]))
        return arcs

    def lancer(self):
        while True:
            print("""
========== THOR : ORDONNANCEMENT SUR UNE SEULE MACHINE ==========
 1. 1||Cmax : ordre de saisie, sans temps mort
 2. 1|ri|Cmax : dates de disponibilité
 3. 1||C : règle SPT
 4. 1||Cw : règle WSPT
 5. 1||Lmax / Tmax : règle EDD
 6. 1||U : algorithme de Moore-Hodgson
 7. 1|ri|C : heuristique SPT parmi les tâches disponibles
 8. 1|set-up|Cmax : heuristique des temps de transition
 9. 1|ri, livraison|Cmax : heuristique de Schrage
10. 1|ri, d~i|Cmax : recherche exhaustive avec élagage
11. 1|prec|Cmax : ordre topologique
12. 1|prec|Lmax : précédence et dates échues
13. 1|prec|U : heuristique avec précédence
14. 1|prec, ri, pi=1|Cmax : précédence, disponibilités et tâches unitaires
15. 1|ri|Lmax : trois cas particuliers du support
 0. Quitter
=================================================================
""")
            choix = input("Votre choix : ").strip()
            try:
                if choix == "0":
                    print("Fin du programme.")
                    break
                elif choix == "1":
                    taches = Saisie.taches(["p"])
                    lignes, cmax = Ordonnanceur.cmax_simple(taches)
                    self.afficher_resultats(taches, lignes)
                    print(f"Cmax = {cmax}")
                elif choix == "2":
                    taches = Saisie.taches(["p", "r"])
                    seq, lignes, cmax = Ordonnanceur.cmax_dates_disponibilite(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Cmax = {cmax}")
                elif choix == "3":
                    taches = Saisie.taches(["p"])
                    seq, lignes, c = Ordonnanceur.spt(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Somme des dates de fin / nombre de tâches = {c:.3f}")
                elif choix == "4":
                    taches = Saisie.taches(["p", "w"])
                    seq, lignes, cw = Ordonnanceur.wspt(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Cw = {cw:.3f}")
                elif choix == "5":
                    taches = Saisie.taches(["p", "d"])
                    seq, lignes, lmax, tmax = Ordonnanceur.edd(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Lmax = {lmax}")
                    print(f"Tmax = {tmax}")
                elif choix == "6":
                    taches = Saisie.taches(["p", "d"])
                    seq, lignes, u, ratio, retardees = Ordonnanceur.moore(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Nombre de tâches en retard U = {u}")
                    print(f"Proportion U/n = {ratio:.3f}")
                    print("Tâches retardées :", ", ".join(x.nom for x in retardees) or "aucune")
                elif choix == "7":
                    taches = Saisie.taches(["p", "r"])
                    seq, lignes, moyenne = Ordonnanceur.heuristique_ri_c(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Moyenne des dates de fin C = {moyenne:.3f}")
                    print("Attention : il s'agit d'une heuristique, pas d'une garantie d'optimalité.")
                elif choix == "8":
                    taches = Saisie.taches(["p"])
                    noms = [x.nom for x in taches]
                    print("\nSaisissez la matrice cij (coût de transition de Ti vers Tj).")
                    matrice = {}
                    for a in noms:
                        matrice[a] = {}
                        for b in noms:
                            if a == b:
                                matrice[a][b] = 0
                            else:
                                matrice[a][b] = Saisie.entier(f"c({a},{b}) : ", 0)
                    seq, lignes, cmax = Ordonnanceur.setup_heuristique(taches, matrice)
                    self.afficher_resultats(seq, lignes)
                    print(f"Cmax avec temps de transition = {cmax}")
                    print("Attention : heuristique approchée, le problème général est difficile.")
                elif choix == "9":
                    taches = Saisie.taches(["p", "r", "q"])
                    seq, lignes, cmax = Ordonnanceur.schrage_livraison(taches)
                    self.afficher_resultats(seq, lignes)
                    print(f"Cmax = max(Ci + qi) = {cmax}")
                elif choix == "10":
                    taches = Saisie.taches(["p", "r", "d"])
                    if len(taches) > 10:
                        print("Avertissement : la recherche exhaustive peut être très longue.")
                        if not Saisie.oui_non("Continuer malgré le nombre de tâches"):
                            continue
                    seq, lignes, cmax, noeuds = Ordonnanceur.dates_limites_exact(taches)
                    if seq is None:
                        print("Aucun ordonnancement faisable ne respecte toutes les dates limites.")
                    else:
                        self.afficher_resultats(seq, lignes)
                        print(f"Cmax optimal trouvé = {cmax}")
                    print(f"Nombre de nœuds explorés = {noeuds}")
                elif choix == "11":
                    taches = Saisie.taches(["p"])
                    arcs = self.saisir_arcs(taches)
                    seq, lignes, cmax = Ordonnanceur.precedence_cmax(taches, arcs)
                    self.afficher_resultats(seq, lignes)
                    print(f"Cmax = {cmax}")
                    print("Tout ordre topologique est optimal pour ce problème.")
                elif choix == "12":
                    taches = Saisie.taches(["p", "d"])
                    arcs = self.saisir_arcs(taches)
                    seq, lignes, dstar, lmax = Ordonnanceur.precedence_lmax(taches, arcs)
                    self.afficher_resultats(seq, lignes)
                    print("Dates échues modifiées d* :", dstar)
                    print(f"Lmax = {lmax}")
                elif choix == "13":
                    taches = Saisie.taches(["p", "d"])
                    arcs = self.saisir_arcs(taches)
                    seq, lignes, u, ratio = Ordonnanceur.precedence_u_heuristique(taches, arcs)
                    self.afficher_resultats(seq, lignes)
                    print(f"Nombre de tâches en retard = {u}")
                    print(f"Proportion = {ratio:.3f}")
                    print("Attention : le support présente ce problème comme NP-difficile ;")
                    print("la méthode codée est l'heuristique proposée.")
                elif choix == "14":
                    taches = Saisie.taches(["r", "p"])
                    arcs = self.saisir_arcs(taches)
                    seq, lignes, cmax, rmod, blocs = Ordonnanceur.precedence_ri_unitaire_cmax(taches, arcs)
                    self.afficher_resultats(seq, lignes)
                    print("Dates de disponibilité modifiées :", rmod)
                    print("Blocs construits :")
                    for bloc in blocs:
                        if bloc["taches"]:
                            print(f"  {bloc['debut']} à {bloc['fin']} : {', '.join(bloc['taches'])}")
                        else:
                            print(f"  Temps d'attente : {bloc['debut']} à {bloc['fin']}")
                    print(f"Cmax = {cmax}")
                elif choix == "15":
                    print("\nChoisissez le cas particulier de 1|ri|Lmax :")
                    print("1. Toutes les dates r_i sont identiques (règle EDD)")
                    print("2. Toutes les dates d_i sont identiques (ordre des r_i)")
                    print("3. Tous les temps p_i valent 1 (EDD parmi les tâches disponibles)")
                    cas = Saisie.entier("Cas : ", 1)
                    if cas not in (1, 2, 3):
                        raise ValueError("Choisissez 1, 2 ou 3.")
                    champs = ["p", "r", "d"]
                    taches = Saisie.taches(champs)
                    seq, lignes, lmax = Ordonnanceur.lmax_avec_disponibilites_cas_particuliers(taches, cas)
                    self.afficher_resultats(seq, lignes)
                    print(f"Lmax = {lmax}")
                else:
                    print("Choix invalide. Sélectionnez un numéro du menu.")
            except (ValueError, KeyError) as erreur:
                print(f"\nImpossible d'exécuter l'algorithme : {erreur}")
            input("\nAppuyez sur Entrée pour revenir au menu...")


def main():
    application = Application()
    application.lancer()


if __name__ == "__main__":
    main()
