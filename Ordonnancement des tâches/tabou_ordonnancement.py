import copy
import random
from collections import deque

# -----------------------------------------------------------------------------
# 1. DÉFINITION DU PROBLÈME (identique à l'exemple précédent)
# -----------------------------------------------------------------------------

# Tâches définies par un dictionnaire : {nom_tache: temps_execution}
TASKS = {
    'Tache_1': 10, 'Tache_2': 8, 'Tache_3': 5, 'Tache_4': 12,
    'Tache_5': 7, 'Tache_6': 15, 'Tache_7': 9, 'Tache_8': 11,
    'Tache_9': 6, 'Tache_10': 4, 'Tache_11': 13, 'Tache_12': 7,
    'Tache_13': 8, 'Tache_14': 10, 'Tache_15': 6
}

# Nombre de machines disponibles.
NUM_MACHINES = 3

# -----------------------------------------------------------------------------
# 2. FONCTIONS DE L'ALGORITHME
# -----------------------------------------------------------------------------

def generate_initial_solution(tasks, num_machines):
    """
    Génère une solution initiale en répartissant les tâches.
    (Identique à la fonction du recuit simulé)
    """
    solution = [[] for _ in range(num_machines)]
    task_names = list(tasks.keys())
    random.shuffle(task_names)
    
    for task_name in task_names:
        machine_loads = [sum(TASKS[t] for t in machine) for machine in solution]
        lightest_machine_idx = machine_loads.index(min(machine_loads))
        solution[lightest_machine_idx].append(task_name)
        
    return solution

def cost_function(solution, tasks):
    """
    Calcule le coût d'une solution (le makespan).
    (Identique à la fonction du recuit simulé)
    """
    machine_loads = [sum(tasks[task_name] for task_name in machine) for machine in solution]
    return max(machine_loads) if machine_loads else 0

def get_neighborhood(solution):
    """
    Génère l'ensemble de toutes les solutions voisines possibles.
    Un voisin est créé en déplaçant une tâche d'une machine à une autre.
    Retourne une liste de tuples: (voisin, mouvement).
    Un 'mouvement' est de la forme (tâche, machine_source, machine_destination).
    """
    neighborhood = []
    num_machines = len(solution)
    
    for machine_source_idx in range(num_machines):
        for task in solution[machine_source_idx]:
            for machine_dest_idx in range(num_machines):
                if machine_source_idx != machine_dest_idx:
                    # Créer une copie pour ne pas altérer l'original
                    neighbor = copy.deepcopy(solution)
                    
                    # Effectuer le mouvement
                    neighbor[machine_source_idx].remove(task)
                    neighbor[machine_dest_idx].append(task)
                    
                    move = (task, machine_source_idx, machine_dest_idx)
                    neighborhood.append((neighbor, move))
                    
    return neighborhood

def tabu_search(tasks, num_machines, max_iterations, tabu_tenure):
    """
    Fonction principale de l'algorithme de Recherche Tabou.
    """
    # 1. Initialisation
    current_solution = generate_initial_solution(tasks, num_machines)
    best_solution = current_solution
    best_cost = cost_function(best_solution, tasks)
    
    # La liste tabou est une 'deque' avec une taille maximale (FIFO)
    tabu_list = deque(maxlen=tabu_tenure)
    
    print(f"Coût initial (Makespan): {best_cost}")
    print("-" * 30)

    # 2. Boucle principale
    for i in range(max_iterations):
        # 3. Génération et évaluation du voisinage
        neighborhood = get_neighborhood(current_solution)
        best_neighbor = None
        best_neighbor_cost = float('inf')
        best_move = None

        for neighbor, move in neighborhood:
            # Le mouvement inverse est celui qui est déclaré tabou
            task, source, dest = move
            reverse_move = (task, dest, source)

            neighbor_cost = cost_function(neighbor, tasks)

            # 4. Sélection du meilleur voisin non-tabou (avec critère d'aspiration)
            is_tabu = reverse_move in tabu_list
            aspiration_criterion_met = neighbor_cost < best_cost

            if (not is_tabu) or aspiration_criterion_met:
                if neighbor_cost < best_neighbor_cost:
                    best_neighbor = neighbor
                    best_neighbor_cost = neighbor_cost
                    best_move = move

        # 5. Mise à jour si un voisin a été trouvé
        if best_neighbor is None:
            # Cas rare où tous les mouvements sont tabous et aucun n'atteint
            # le critère d'aspiration. On arrête.
            print("Arrêt : plus aucun mouvement non-tabou possible.")
            break
            
        current_solution = best_neighbor
        current_cost = best_neighbor_cost
        
        # Le mouvement effectué est ajouté à la liste tabou
        tabu_list.append(best_move)
        
        # 6. Mise à jour de la meilleure solution globale
        if current_cost < best_cost:
            best_solution = current_solution
            best_cost = current_cost
            print(f"Itération {i+1}: Nouvelle meilleure solution trouvée ! Makespan = {best_cost}")

    return best_solution, best_cost

# -----------------------------------------------------------------------------
# 3. EXÉCUTION DE L'ALGORITHME
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # Paramètres de la recherche tabou
    MAX_ITERATIONS = 500  # Nombre d'itérations à effectuer
    TABU_TENURE = 15      # Durée tabou : nombre d'itérations pendant lesquelles
                          # un mouvement inverse est interdit.

    print("--- Problème d'Ordonnancement des Tâches avec Recherche Tabou ---")
    print(f"Nombre de tâches: {len(TASKS)}")
    print(f"Nombre de machines: {NUM_MACHINES}")
    print("\nLancement de l'optimisation...")
    
    best_schedule, min_makespan = tabu_search(
        TASKS, 
        NUM_MACHINES, 
        MAX_ITERATIONS, 
        TABU_TENURE
    )
    
    print("\n--- Optimisation Terminée ---")
    print(f"Meilleur Makespan trouvé: {min_makespan}")
    print("\nRépartition optimale des tâches sur les machines:")
    
    total_load_check = 0
    for i, machine in enumerate(best_schedule):
        machine_load = sum(TASKS[t] for t in machine)
        total_load_check += machine_load
        print(f"  Machine {i+1} (Charge totale: {machine_load}): {', '.join(machine)}")
        
    print("-" * 30)
    print(f"Vérification - Charge totale distribuée: {total_load_check}")
    print(f"Vérification - Charge totale initiale:  {sum(TASKS.values())}")