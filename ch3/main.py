"""
Application d'ordonnancement sur machines paralleles
Basee sur les algorithmes presentes dans les PDF du cours THOR.

Execution:
    python main.py

Aucune bibliotheque externe n'est necessaire.
"""

from dataclasses import dataclass, field
from typing import Optional
import math


# ----------------------------- MODELE POO -----------------------------

@dataclass
class Task:
    id: str
    p: int                         # duree de traitement
    r: int = 0                     # date de disponibilite
    d: int = 0                     # date echue
    w: int = 1                     # poids
    predecessors: list[str] = field(default_factory=list)

    def __post_init__(self):
        if self.p <= 0:
            raise ValueError("La duree p doit etre strictement positive.")
        if self.r < 0:
            raise ValueError("La date de disponibilite r doit etre positive ou nulle.")
        if self.w <= 0:
            raise ValueError("Le poids w doit etre strictement positif.")


@dataclass
class Assignment:
    task: Task
    machine: int
    start: int
    end: int

    @property
    def completion(self):
        return self.end

    @property
    def lateness(self):
        return self.end - self.task.d


class Machine:
    def __init__(self, machine_id: int):
        self.id = machine_id
        self.available_at = 0
        self.assignments: list[Assignment] = []

    def add(self, task: Task, start: int, duration: Optional[int] = None):
        duration = task.p if duration is None else duration
        item = Assignment(task, self.id, start, start + duration)
        self.assignments.append(item)
        self.available_at = item.end
        return item


class Scheduler:
    def __init__(self, tasks: list[Task], machine_count: int):
        if machine_count < 1:
            raise ValueError("Il faut au moins une machine.")
        if not tasks:
            raise ValueError("Il faut au moins une tache.")
        ids = [t.id for t in tasks]
        if len(ids) != len(set(ids)):
            raise ValueError("Les identifiants des taches doivent etre uniques.")
        self.tasks = tasks
        self.machine_count = machine_count
        self.machines = [Machine(i + 1) for i in range(machine_count)]

    def reset(self):
        self.machines = [Machine(i + 1) for i in range(self.machine_count)]

    def display(self, title: str, assignments: list[Assignment], metrics=None):
        print("\n" + "=" * 68)
        print(title)
        print("=" * 68)
        print(f"{'Machine':<10}{'Tache':<12}{'Debut':>10}{'Fin':>10}{'Lateness':>12}")
        for a in sorted(assignments, key=lambda x: (x.machine, x.start, x.task.id)):
            print(f"M{a.machine:<9}{a.task.id:<12}{a.start:>10}{a.end:>10}{a.lateness:>12}")
        print("-" * 68)
        if metrics:
            for key, value in metrics.items():
                print(f"{key}: {value}")
        # Representation textuelle simple de chaque machine
        for m in range(1, self.machine_count + 1):
            line = sorted([a for a in assignments if a.machine == m],
                          key=lambda x: x.start)
            print(f"M{m}: " + " | ".join(
                f"{a.task.id}[{a.start},{a.end}]" for a in line
            ))
        print("=" * 68)


# ----------------------------- OUTILS INPUT -----------------------------

def read_int(prompt, minimum=None, default=None):
    while True:
        raw = input(prompt).strip()
        if raw == "" and default is not None:
            return default
        try:
            value = int(raw)
            if minimum is not None and value < minimum:
                print(f"Veuillez entrer un entier >= {minimum}.")
                continue
            return value
        except ValueError:
            print("Entree invalide : veuillez saisir un entier.")

def read_tasks(n, fields):
    tasks = []
    print("\nSaisie des donnees des taches :")
    for i in range(1, n + 1):
        print(f"\n--- Tache T{i} ---")
        p = read_int("Duree de traitement p : ", 1)
        r = read_int("Date de disponibilite r [0] : ", 0, 0) if "r" in fields else 0
        d = read_int("Date echue d : ", 0) if "d" in fields else 0
        w = read_int("Poids w [1] : ", 1, 1) if "w" in fields else 1
        tasks.append(Task(f"T{i}", p, r, d, w))
    return tasks

def read_machine_count():
    return read_int("Nombre de machines m : ", 1)


# ----------------------------- ALGORITHMES -----------------------------

def mcnaughton(tasks, m):
    """P|pmtn|Cmax : algorithme de McNaughton, optimal."""
    cmax = max(max(t.p for t in tasks),
               math.ceil(sum(t.p for t in tasks) / m))
    result = []
    machine = 1
    current = 0
    for task in tasks:
        remaining = task.p
        while remaining:
            room = cmax - current
            piece = min(remaining, room)
            result.append(Assignment(task, machine, current, current + piece))
            remaining -= piece
            if remaining:
                machine += 1
                current = 0
            else:
                current += piece
                if current == cmax:
                    machine += 1
                    current = 0
    return result, cmax

def list_scheduling(tasks, m):
    """P||Cmax : affecte la prochaine tache a la machine la plus tot libre."""
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    for task in tasks:
        machine = min(machines, key=lambda x: (x.available_at, x.id))
        result.append(machine.add(task, machine.available_at))
    return result, max(x.available_at for x in machines)

def spt_average_completion(tasks, m):
    """P||C : tri SPT puis affectation a la premiere machine libre."""
    result, cmax = list_scheduling(sorted(tasks, key=lambda t: (t.p, t.id)), m)
    average = sum(a.end for a in result) / len(tasks)
    return result, average, cmax

def unit_weighted_completion(tasks, m):
    """P|p_i=1|Cw : ordre decroissant des poids et affectation par liste."""
    ordered = sorted(tasks, key=lambda t: (-t.w, t.id))
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    for task in ordered:
        machine = min(machines, key=lambda x: (x.available_at, x.id))
        result.append(machine.add(task, machine.available_at))
    weighted_sum = sum(a.task.w * a.end for a in result)
    total_weight = sum(t.w for t in tasks)
    return result, weighted_sum, weighted_sum / total_weight

def unit_release_lmax(tasks, m):
    """P|p_i=1,r_i|Lmax : algorithme du cours, optimal."""
    remaining = tasks[:]
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    t = min(x.r for x in remaining)
    while remaining:
        available = [x for x in remaining if x.r <= t]
        if not available:
            t = min(x.r for x in remaining)
            available = [x for x in remaining if x.r <= t]
        # Les machines libres a l'instant t sont utilisees une a une.
        free = [x for x in machines if x.available_at <= t]
        if not free:
            t = min(x.available_at for x in machines)
            continue
        for machine in free:
            available = [x for x in remaining if x.r <= t]
            if not available:
                break
            task = min(available, key=lambda x: (x.d, x.id))
            result.append(machine.add(task, t))
            remaining.remove(task)
        if remaining and not any(x.r <= t for x in remaining):
            t = min(x.r for x in remaining)
        elif remaining and all(x.available_at > t for x in machines):
            t = min(x.available_at for x in machines)
    lmax = max(a.end - a.task.d for a in result)
    return result, lmax

def general_release_lmax_heuristic(tasks, m):
    """Pm|r_i|Lmax : heuristique du cours (EDD, puis plus petite duree en egalite)."""
    remaining = tasks[:]
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    while remaining:
        machine = min(machines, key=lambda x: (x.available_at, x.id))
        t = machine.available_at
        available = [x for x in remaining if x.r <= t]
        if not available:
            t = min(x.r for x in remaining)
            machine.available_at = max(machine.available_at, t)
            available = [x for x in remaining if x.r <= t]
        earliest_due = min(x.d for x in available)
        tied = [x for x in available if x.d == earliest_due]
        task = min(tied, key=lambda x: (x.p, x.id))
        result.append(machine.add(task, t))
        remaining.remove(task)
    lmax = max(a.end - a.task.d for a in result)
    return result, lmax

def unit_jobs_u(tasks, m):
    """P|p_i=1|U : regle EDD; retourne le nombre de taches en retard."""
    ordered = sorted(tasks, key=lambda t: (t.d, t.id))
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    for task in ordered:
        machine = min(machines, key=lambda x: (x.available_at, x.id))
        result.append(machine.add(task, machine.available_at))
    late = sum(1 for a in result if a.end > a.task.d)
    return result, late

def unit_jobs_weighted_u(tasks, m):
    """
    P|p_i=1|Uw : selection des taches de poids maximal sous contraintes
    de dates echues (slots de capacite m par unite de temps).
    Les taches non retenues sont placees a la fin.
    """
    ordered = sorted(tasks, key=lambda t: (t.d, t.id))
    selected = []
    rejected = []
    # A chaque date echue d, au plus m*d taches peuvent etre traitees.
    import heapq
    chosen_heap = []
    chosen_set = set()
    for task in ordered:
        heapq.heappush(chosen_heap, (task.w, task.id, task))
        chosen_set.add(task.id)
        capacity = max(0, m * task.d)
        while len(chosen_heap) > capacity:
            _, removed_id, removed_task = heapq.heappop(chosen_heap)
            chosen_set.discard(removed_id)
    selected = [t for t in ordered if t.id in chosen_set]
    rejected = [t for t in ordered if t.id not in chosen_set]
    machines = [Machine(i + 1) for i in range(m)]
    result = []
    for task in selected + rejected:
        machine = min(machines, key=lambda x: (x.available_at, x.id))
        result.append(machine.add(task, machine.available_at))
    tardy_weight = sum(a.task.w for a in result if a.end > a.task.d)
    total_weight = sum(t.w for t in tasks)
    return result, tardy_weight, tardy_weight / total_weight

def hu_intree(tasks, m):
    """P|in-tree,p_i=1|Cmax : algorithme de Hu, niveaux decroissants."""
    by_id = {t.id: t for t in tasks}
    successor_count = {t.id: 0 for t in tasks}
    for task in tasks:
        for pred in task.predecessors:
            if pred not in by_id:
                raise ValueError(f"Predecesseur inconnu : {pred}")
            successor_count[pred] += 1
    # Dans un in-tree, chaque tache a au plus un successeur.
    if any(v > 1 for v in successor_count.values()):
        raise ValueError("Le graphe saisi n'est pas un in-tree : un noeud a plusieurs successeurs.")
    successors = {t.id: [] for t in tasks}
    for task in tasks:
        for pred in task.predecessors:
            successors[pred].append(task.id)
    levels = {}
    visiting = set()
    def level(node):
        if node in levels:
            return levels[node]
        if node in visiting:
            raise ValueError("Cycle detecte dans le graphe.")
        visiting.add(node)
        if not successors[node]:
            value = 1
        else:
            value = 1 + max(level(s) for s in successors[node])
        visiting.remove(node)
        levels[node] = value
        return value
    for task in tasks:
        level(task.id)

    remaining = set(by_id)
    completed = set()
    result = []
    time = 0
    while remaining:
        ready = [by_id[x] for x in remaining
                 if all(p in completed for p in by_id[x].predecessors)]
        ready.sort(key=lambda x: (-levels[x.id], x.id))
        if not ready:
            raise ValueError("Graphe invalide ou cyclique : aucune tache disponible.")
        for task in ready[:m]:
            machine_id = len([a for a in result if a.start == time]) + 1
            result.append(Assignment(task, machine_id, time, time + 1))
            completed.add(task.id)
            remaining.remove(task.id)
        time += 1
    return result, max(a.end for a in result), levels

def exact_single_machine_ri_lmax(tasks):
    """
    1|r_i|Lmax du modele Model.pdf.
    Resolution exacte par enumeration des permutations (factorielle).
    Adapte aux petites instances; les dates de debut sont max(fin precedente, r_i).
    """
    if len(tasks) > 10:
        raise ValueError("Resolution exacte limitee a 10 taches pour eviter un temps de calcul excessif.")
    best = {"lmax": float("inf"), "order": None, "assignments": None}
    def search(remaining, time, current_max, order, assignments):
        if not remaining:
            if current_max < best["lmax"]:
                best.update(lmax=current_max, order=order[:], assignments=assignments[:])
            return
        if current_max >= best["lmax"]:
            return
        for task in remaining:
            start = max(time, task.r)
            end = start + task.p
            lateness = end - task.d
            search([x for x in remaining if x.id != task.id],
                   end, max(current_max, lateness),
                   order + [task.id],
                   assignments + [Assignment(task, 1, start, end)])
    search(tasks[:], 0, float("-inf"), [], [])
    return best["assignments"], best["lmax"], best["order"]


# ----------------------------- INTERFACE CONSOLE -----------------------------

def print_menu():
    print("""
================ APPLICATION D'ORDONNANCEMENT ================
 1. P|pmtn|Cmax              - McNaughton (preemptif, optimal)
 2. P||Cmax                  - List Scheduling (approximation)
 3. P||C                     - Regle SPT
 4. P|pi=1|Cw                - Poids decroissants
 5. P|pi=1,ri|Lmax           - Dates de disponibilite (optimal)
 6. Pm|ri|Lmax               - Heuristique du cours
 7. P|pi=1|U                 - Regle EDD
 8. P|pi=1|Uw                - Minimisation du poids en retard
 9. P|in-tree,pi=1|Cmax      - Algorithme de Hu
10. 1|ri|Lmax                - Modele de Model.pdf (exact, petites instances)
 0. Quitter
==============================================================
""")

def ask_precedence(tasks):
    print("\nSaisissez les predecesseurs de chaque tache.")
    print("Exemple : pour T3 ayant T1 et T2 comme predecesseurs, saisir : 1,2")
    ids = {t.id for t in tasks}
    for task in tasks:
        raw = input(f"Predecesseurs de {task.id} (laisser vide si aucun) : ").strip()
        if raw:
            values = [x.strip().upper() for x in raw.split(",") if x.strip()]
            task.predecessors = [x if x.startswith("T") else "T" + x for x in values]
            if any(x not in ids for x in task.predecessors):
                raise ValueError("Un predecesseur saisi n'existe pas.")

def main():
    print("Bienvenue dans l'application d'ordonnancement THOR.")
    while True:
        print_menu()
        choice = read_int("Votre choix : ", 0, None)
        if choice == 0:
            print("Fin du programme. Au revoir !")
            break
        try:
            if choice == 1:
                n = read_int("Nombre de taches : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, set())
                result, cmax = mcnaughton(tasks, m)
                Scheduler(tasks, m).display("McNaughton - P|pmtn|Cmax",
                                            result, {"Cmax optimal": cmax})
            elif choice == 2:
                n = read_int("Nombre de taches : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, set())
                result, cmax = list_scheduling(tasks, m)
                Scheduler(tasks, m).display("List Scheduling - P||Cmax",
                                            result, {"Cmax obtenu": cmax,
                                                     "Borne inferieure": max(max(t.p for t in tasks),
                                                     math.ceil(sum(t.p for t in tasks) / m))})
            elif choice == 3:
                n = read_int("Nombre de taches : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, set())
                result, average, cmax = spt_average_completion(tasks, m)
                Scheduler(tasks, m).display("SPT - P||C",
                                            result, {"Somme des dates de fin": sum(a.end for a in result),
                                                     "Temps de fin moyen": round(average, 3)})
            elif choice == 4:
                n = read_int("Nombre de taches (p=1 automatiquement) : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, {"w"})
                result, total, average = unit_weighted_completion(tasks, m)
                Scheduler(tasks, m).display("Poids decroissants - P|pi=1|Cw",
                                            result, {"Somme w_i*C_i": total,
                                                     "Cw moyen pondere": round(average, 3)})
            elif choice == 5:
                n = read_int("Nombre de taches (p=1 automatiquement) : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, {"r", "d"})
                result, lmax = unit_release_lmax(tasks, m)
                Scheduler(tasks, m).display("P|pi=1,ri|Lmax",
                                            result, {"Lmax": lmax})
            elif choice == 6:
                n = read_int("Nombre de taches : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, {"r", "d"})
                result, lmax = general_release_lmax_heuristic(tasks, m)
                Scheduler(tasks, m).display("Heuristique Pm|ri|Lmax",
                                            result, {"Lmax heuristique": lmax,
                                                     "Nature": "Heuristique, pas necessairement optimale"})
            elif choice == 7:
                n = read_int("Nombre de taches (p=1 automatiquement) : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, {"d"})
                result, late = unit_jobs_u(tasks, m)
                Scheduler(tasks, m).display("EDD - P|pi=1|U",
                                            result, {"Nombre de taches en retard U": late})
            elif choice == 8:
                n = read_int("Nombre de taches (p=1 automatiquement) : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, {"d", "w"})
                result, tardy_weight, ratio = unit_jobs_weighted_u(tasks, m)
                Scheduler(tasks, m).display("P|pi=1|Uw",
                                            result, {"Poids total des taches en retard": tardy_weight,
                                                     "Uw": round(ratio, 4)})
            elif choice == 9:
                n = read_int("Nombre de taches (p=1 automatiquement) : ", 1)
                m = read_machine_count()
                tasks = read_tasks(n, set())
                ask_precedence(tasks)
                result, cmax, levels = hu_intree(tasks, m)
                Scheduler(tasks, m).display("Algorithme de Hu - P|in-tree,pi=1|Cmax",
                                            result, {"Cmax": cmax,
                                                     "Niveaux": levels})
            elif choice == 10:
                n = read_int("Nombre de taches (maximum 10) : ", 1, 10)
                tasks = read_tasks(n, {"r", "d"})
                result, lmax, order = exact_single_machine_ri_lmax(tasks)
                Scheduler(tasks, 1).display("Modele 1|ri|Lmax - resolution exacte",
                                            result, {"Ordre optimal trouve": " -> ".join(order),
                                                     "Lmax optimal": lmax,
                                                     "Methode": "Enumeration exacte des permutations"})
            else:
                print("Choix inconnu. Selectionnez un numero du menu.")
        except (ValueError, KeyError) as error:
            print(f"\nErreur : {error}")
        input("\nAppuyez sur Entree pour revenir au menu...")

if __name__ == "__main__":
    main()
