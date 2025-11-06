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
# 2. CLASSE DE L'ALGORITHME GÉNÉTIQUE (avec ajout de la sélection par roulette)
# -----------------------------------------------------------------------------

class GeneticAlgorithm:
    def __init__(self, population_size, generations, crossover_rate, mutation_rate,
                 selection_method='roulette', crossover_method='uniform', elitism_size=1):
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.selection_method = selection_method
        self.crossover_method = crossover_method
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

    # --- NOUVELLE MÉTHODE DE SÉLECTION PAR ROULETTE ---
    def _roulette_wheel_selection(self, population_with_fitness):
        total_fitness = sum(fitness for _, fitness in population_with_fitness)
        
        # Si toutes les fitness sont à zéro, choisir au hasard
        if total_fitness == 0:
            return random.choice(population_with_fitness)[0]

        pick = random.uniform(0, total_fitness)
        current = 0
        for individual, fitness in population_with_fitness:
            current += fitness
            if current > pick:
                return individual
        # Fallback pour les erreurs de précision numérique
        return population_with_fitness[-1][0]

    # --- Méthodes de CROISEMENT (inchangées) ---
    def _single_point_crossover(self, parent1, parent2):
        point = random.randint(1, self.num_tasks - 1)
        return parent1[:point] + parent2[point:], parent2[:point] + parent1[point:]

    def _two_point_crossover(self, parent1, parent2):
        p1, p2 = sorted(random.sample(range(1, self.num_tasks), 2))
        return parent1[:p1] + parent2[p1:p2] + parent1[p2:], parent2[:p1] + parent1[p1:p2] + parent2[p2:]

    def _uniform_crossover(self, parent1, parent2):
        child1, child2 = list(parent1), list(parent2)
        for i in range(self.num_tasks):
            if random.random() < 0.5:
                child1[i], child2[i] = child2[i], child1[i]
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
            
            # Mise à jour de la meilleure solution
            current_best = max(pop_with_fitness, key=lambda x: x[1])
            if current_best[1] > best_fitness_overall:
                best_fitness_overall = current_best[1]
                best_solution_overall = current_best[0]

            new_population = []
            
            # Élitism: conserver les meilleurs individus
            pop_with_fitness.sort(key=lambda x: x[1], reverse=True)
            for i in range(self.elitism_size):
                new_population.append(pop_with_fitness[i][0])
            
            while len(new_population) < self.population_size:
                # Sélection par roulette
                parent1 = self._roulette_wheel_selection(pop_with_fitness)
                parent2 = self._roulette_wheel_selection(pop_with_fitness)
                
                # Croisement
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
    # --- Paramètres communs ---
    POPULATION_SIZE = 100
    GENERATIONS = 150
    CROSSOVER_RATE = 0.85
    MUTATION_RATE = 0.05
    ELITISM_SIZE = 2

    crossover_methods_to_test = ['single_point', 'two_point', 'uniform']
    results = {}

    print("--- Problème d'Ordonnancement avec Algorithme Génétique ---")
    print(f"Méthode de Sélection Fixe : Sélection par Roulette ('roulette')\n")

    for crossover_type in crossover_methods_to_test:
        print(f"************************************************************")
        print(f"*** DÉBUT DE L'EXÉCUTION AVEC CROISEMENT : {crossover_type.upper()} ***")
        print(f"************************************************************")
        
        ga = GeneticAlgorithm(
            population_size=POPULATION_SIZE,
            generations=GENERATIONS,
            crossover_rate=CROSSOVER_RATE,
            mutation_rate=MUTATION_RATE,
            selection_method='roulette', # Fixé comme demandé
            crossover_method=crossover_type,
            elitism_size=ELITISM_SIZE
        )

        best_chromosome, min_makespan = ga.run()
        results[crossover_type] = min_makespan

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