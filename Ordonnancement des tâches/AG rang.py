import random
import copy

# -----------------------------------------------------------------------------
# 1. DÉFINITION DU PROBLÈME
# -----------------------------------------------------------------------------
TASKS = {
    'Tache_1': 10, 'Tache_2': 8, 'Tache_3': 5, 'Tache_4': 12, 'Tache_5': 7, 
    'Tache_6': 15, 'Tache_7': 9, 'Tache_8': 11, 'Tache_9': 6, 'Tache_10': 4,
    'Tache_11': 13, 'Tache_12': 7, 'Tache_13': 8, 'Tache_14': 10, 'Tache_15': 6
}
NUM_MACHINES = 3
TASK_LIST = list(TASKS.items())

# -----------------------------------------------------------------------------
# 2. CLASSE DE L'ALGORITHME GÉNÉTIQUE (Identique à la précédente)
#    Elle contient déjà toute la logique nécessaire.
# -----------------------------------------------------------------------------

class GeneticAlgorithm:
    def __init__(self, population_size, generations, crossover_rate, mutation_rate,
                 selection_method='rank', crossover_method='uniform', elitism_size=1):
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.selection_method = selection_method # Sera fixé à 'rank'
        self.crossover_method = crossover_method # Variera
        self.elitism_size = elitism_size
        
        self.num_tasks = len(TASK_LIST)
        self.population = []

    def _create_individual(self):
        return [random.randint(0, NUM_MACHINES - 1) for _ in range(self.num_tasks)]

    def _calculate_makespan(self, individual):
        machine_loads = [0] * NUM_MACHINES
        for i, machine_idx in enumerate(individual):
            _, task_duration = TASK_LIST[i]
            machine_loads[machine_idx] += task_duration
        return max(machine_loads) if machine_loads else 0

    def _calculate_fitness(self, individual):
        makespan = self._calculate_makespan(individual)
        return 1.0 / makespan if makespan != 0 else 0

    def _initialize_population(self):
        self.population = [self._create_individual() for _ in range(self.population_size)]

    # --- Méthode de SÉLECTION PAR RANG ---
    def _rank_selection(self, population_with_fitness):
        sorted_population = sorted(population_with_fitness, key=lambda x: x[1], reverse=True)
        rank_sum = sum(range(1, len(sorted_population) + 1))
        selection_probs = [(len(sorted_population) - i) / rank_sum for i in range(len(sorted_population))]
        
        pick = random.uniform(0, 1) # Note: sum(selection_probs) est 1
        current = 0
        for i, individual_tuple in enumerate(sorted_population):
            current += selection_probs[i]
            if current > pick:
                return individual_tuple[0]
        return sorted_population[-1][0]

    # --- Méthodes de CROISEMENT ---
    def _single_point_crossover(self, parent1, parent2):
        point = random.randint(1, self.num_tasks - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2

    def _two_point_crossover(self, parent1, parent2):
        p1, p2 = sorted(random.sample(range(1, self.num_tasks), 2))
        child1 = parent1[:p1] + parent2[p1:p2] + parent1[p2:]
        child2 = parent2[:p1] + parent1[p1:p2] + parent2[p2:]
        return child1, child2

    def _uniform_crossover(self, parent1, parent2):
        child1, child2 = [], []
        for i in range(self.num_tasks):
            if random.random() < 0.5:
                child1.append(parent1[i]); child2.append(parent2[i])
            else:
                child1.append(parent2[i]); child2.append(parent1[i])
        return child1, child2
        
    def _mutate(self, individual):
        for i in range(self.num_tasks):
            if random.random() < self.mutation_rate:
                original_machine = individual[i]
                possible_new_machines = [m for m in range(NUM_MACHINES) if m != original_machine]
                if possible_new_machines:
                    individual[i] = random.choice(possible_new_machines)
        return individual

    def run(self):
        self._initialize_population()
        best_solution_overall = None
        best_fitness_overall = -1

        for generation in range(self.generations):
            pop_with_fitness = [(ind, self._calculate_fitness(ind)) for ind in self.population]
            pop_with_fitness.sort(key=lambda x: x[1], reverse=True)
            
            if pop_with_fitness[0][1] > best_fitness_overall:
                best_fitness_overall = pop_with_fitness[0][1]
                best_solution_overall = pop_with_fitness[0][0]

            new_population = []
            
            # Élitism
            for i in range(self.elitism_size):
                new_population.append(pop_with_fitness[i][0])
            
            while len(new_population) < self.population_size:
                # Sélection (toujours par rang ici)
                parent1 = self._rank_selection(pop_with_fitness)
                parent2 = self._rank_selection(pop_with_fitness)
                
                # Croisement (selon la méthode choisie)
                if random.random() < self.crossover_rate:
                    if self.crossover_method == 'single_point':
                        child1, child2 = self._single_point_crossover(parent1, parent2)
                    elif self.crossover_method == 'two_point':
                        child1, child2 = self._two_point_crossover(parent1, parent2)
                    elif self.crossover_method == 'uniform':
                        child1, child2 = self._uniform_crossover(parent1, parent2)
                else:
                    child1, child2 = parent1, parent2
                
                new_population.append(self._mutate(child1))
                if len(new_population) < self.population_size:
                    new_population.append(self._mutate(child2))

            self.population = new_population
        
        final_makespan = self._calculate_makespan(best_solution_overall)
        print(f"Meilleur Makespan trouvé : {final_makespan:.2f}")
        return best_solution_overall, final_makespan

# -----------------------------------------------------------------------------
# 3. EXÉCUTION DE L'ALGORITHME POUR CHAQUE TYPE DE CROISEMENT
# -----------------------------------------------------------------------------

def decode_solution(solution):
    schedule = [[] for _ in range(NUM_MACHINES)]
    for i, machine_idx in enumerate(solution):
        task_name, _ = TASK_LIST[i]
        schedule[machine_idx].append(task_name)
    return schedule

if __name__ == "__main__":
    # --- Paramètres communs pour toutes les exécutions ---
    POPULATION_SIZE = 100
    GENERATIONS = 150
    CROSSOVER_RATE = 0.85
    MUTATION_RATE = 0.05
    ELITISM_SIZE = 2

    # Liste des méthodes de croisement à tester
    crossover_methods_to_test = ['single_point', 'two_point', 'uniform']
    results = {}

    print("--- Problème d'Ordonnancement avec Algorithme Génétique ---")
    print(f"Méthode de Sélection Fixe : Sélection par Rang ('rank')\n")

    for crossover_type in crossover_methods_to_test:
        print(f"************************************************************")
        print(f"*** DÉBUT DE L'EXÉCUTION AVEC CROISEMENT : {crossover_type.upper()} ***")
        print(f"************************************************************")
        
        # Instanciation de l'algorithme avec la configuration actuelle
        ga = GeneticAlgorithm(
            population_size=POPULATION_SIZE,
            generations=GENERATIONS,
            crossover_rate=CROSSOVER_RATE,
            mutation_rate=MUTATION_RATE,
            selection_method='rank', # Fixé comme demandé
            crossover_method=crossover_type,
            elitism_size=ELITISM_SIZE
        )

        best_chromosome, min_makespan = ga.run()
        results[crossover_type] = min_makespan # Sauvegarde du résultat

        # Affichage de la meilleure solution trouvée pour cette méthode
        final_schedule = decode_solution(best_chromosome)
        print("\nMeilleure répartition trouvée pour cette méthode :")
        for i, machine_tasks in enumerate(final_schedule):
            machine_load = sum(TASKS[t] for t in machine_tasks)
            print(f"  Machine {i+1} (Charge: {machine_load}): {', '.join(machine_tasks)}")
        print("\n")

    # --- Résumé final ---
    print("============================================================")
    print("                  RÉSUMÉ DES RÉSULTATS")
    print("============================================================")
    print("Meilleur makespan trouvé pour chaque type de croisement :")
    for method, makespan in results.items():
        print(f"  - {method.replace('_', ' ').title()}: {makespan:.2f}")

    best_method = min(results, key=results.get)
    print(f"\nLa méthode la plus performante dans cette exécution a été : '{best_method.upper()}'")
    print("============================================================")