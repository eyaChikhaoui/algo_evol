import math
import random
import matplotlib.pyplot as plt

# -----------------------------------------------------------------------------
# 1. DÉFINITION DU PROBLÈME
# -----------------------------------------------------------------------------
CITIES = {
    'A': (60, 200), 'B': (180, 200), 'C': (80, 180), 'D': (140, 180),
    'E': (20, 160), 'F': (100, 160), 'G': (200, 160), 'H': (140, 140),
    'I': (40, 120), 'J': (100, 120), 'K': (180, 100), 'L': (60, 80),
    'M': (120, 80), 'N': (180, 60), 'O': (20, 40), 'P': (100, 40),
    'Q': (200, 40), 'R': (20, 20), 'S': (60, 20), 'T': (160, 20)
}
CITY_NAMES = list(CITIES.keys())

# -----------------------------------------------------------------------------
# 2. CLASSE DE L'ALGORITHME GÉNÉTIQUE (MISE À JOUR)
# -----------------------------------------------------------------------------

class GeneticAlgorithmTSP:
    def __init__(self, population_size, generations, crossover_rate, mutation_rate,
                 crossover_method='ordered', elitism_size=1):
        # ... (constructeur inchangé)
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.crossover_method = crossover_method
        self.elitism_size = elitism_size
        self.population = []

    # --- Fonctions de base (inchangées) ---
    def _create_individual(self):
        return random.sample(CITY_NAMES, len(CITY_NAMES))

    def _calculate_tour_distance(self, tour):
        total_distance = 0
        for i in range(len(tour)):
            coord1 = CITIES[tour[i]]
            coord2 = CITIES[tour[(i + 1) % len(tour)]]
            total_distance += math.sqrt((coord1[0] - coord2[0])**2 + (coord1[1] - coord2[1])**2)
        return total_distance

    def _calculate_fitness(self, individual):
        return 1.0 / self._calculate_tour_distance(individual)

    def _initialize_population(self):
        self.population = [self._create_individual() for _ in range(self.population_size)]

    # --- Méthodes de sélection et croisement (inchangées) ---
    def _roulette_wheel_selection(self, population_with_fitness):
        total_fitness = sum(fitness for _, fitness in population_with_fitness)
        if total_fitness == 0: return random.choice(population_with_fitness)[0]
        pick = random.uniform(0, total_fitness)
        current = 0
        for individual, fitness in population_with_fitness:
            current += fitness
            if current > pick: return individual
        return population_with_fitness[-1][0]

    def _ordered_crossover(self, parent1, parent2):
        size = len(parent1)
        child1, child2 = [None] * size, [None] * size
        start, end = sorted(random.sample(range(size), 2))
        child1[start:end] = parent1[start:end]
        p2_genes = [item for item in parent2 if item not in child1]
        idx = 0
        for i in range(size):
            if child1[i] is None: child1[i] = p2_genes[idx]; idx += 1
        child2[start:end] = parent2[start:end]
        p1_genes = [item for item in parent1 if item not in child2]
        idx = 0
        for i in range(size):
            if child2[i] is None: child2[i] = p1_genes[idx]; idx += 1
        return child1, child2

    def _partially_mapped_crossover(self, parent1, parent2):
        size = len(parent1)
        child1, child2 = [-1]*size, [-1]*size
        p1, p2 = sorted(random.sample(range(size), 2))
        child1[p1:p2] = parent1[p1:p2]
        mapping = {parent1[i]: parent2[i] for i in range(p1, p2)}
        for i in list(range(p1)) + list(range(p2, size)):
            gene = parent2[i]
            while gene in mapping: gene = mapping[gene]
            child1[i] = gene
        child2[p1:p2] = parent2[p1:p2]
        mapping = {parent2[i]: parent1[i] for i in range(p1, p2)}
        for i in list(range(p1)) + list(range(p2, size)):
            gene = parent1[i]
            while gene in mapping: gene = mapping[gene]
            child2[i] = gene
        return child1, child2

    def _swap_mutation(self, individual):
        if random.random() < self.mutation_rate:
            idx1, idx2 = random.sample(range(len(individual)), 2)
            individual[idx1], individual[idx2] = individual[idx2], individual[idx1]
        return individual

    # --- Boucle Principale (MISE À JOUR) ---
    def run(self):
        self._initialize_population()
        best_solution_overall = None
        best_fitness_overall = -1
        history = [] # <--- NOUVEAU : Pour stocker l'historique des distances

        for generation in range(self.generations):
            pop_with_fitness = [(ind, self._calculate_fitness(ind)) for ind in self.population]
            
            current_best = max(pop_with_fitness, key=lambda x: x[1])
            if current_best[1] > best_fitness_overall:
                best_fitness_overall = current_best[1]
                best_solution_overall = current_best[0]
            
            # Enregistrer la meilleure distance de cette génération
            history.append(1 / best_fitness_overall)

            new_population = []
            pop_with_fitness.sort(key=lambda x: x[1], reverse=True)
            for i in range(self.elitism_size): new_population.append(pop_with_fitness[i][0])

            while len(new_population) < self.population_size:
                parent1 = self._roulette_wheel_selection(pop_with_fitness)
                parent2 = self._roulette_wheel_selection(pop_with_fitness)
                
                if random.random() < self.crossover_rate:
                    if self.crossover_method == 'ordered':
                        child1, child2 = self._ordered_crossover(parent1, parent2)
                    elif self.crossover_method == 'pmx':
                        child1, child2 = self._partially_mapped_crossover(parent1, parent2)
                else:
                    child1, child2 = parent1[:], parent2[:]

                new_population.append(self._swap_mutation(child1))
                if len(new_population) < self.population_size:
                    new_population.append(self._swap_mutation(child2))

            self.population = new_population
        
        final_distance = self._calculate_tour_distance(best_solution_overall)
        # Retourner l'historique en plus des résultats finaux
        return best_solution_overall, final_distance, history

# -----------------------------------------------------------------------------
# 3. NOUVELLES FONCTIONS DE VISUALISATION
# -----------------------------------------------------------------------------

def plot_tour(tour, cities_data, title):
    """Affiche le graphique du parcours final."""
    x_coords = [cities_data[city][0] for city in tour]
    y_coords = [cities_data[city][1] for city in tour]
    x_coords.append(cities_data[tour[0]][0])
    y_coords.append(cities_data[tour[0]][1])
    
    plt.figure(figsize=(8, 6))
    plt.plot(x_coords, y_coords, 'o-')
    for city, (x, y) in cities_data.items():
        plt.text(x, y + 2, city)
    plt.title(title)
    plt.xlabel("Coordonnée X")
    plt.ylabel("Coordonnée Y")
    plt.grid(True)
    
def plot_convergence_graph(histories):
    """
    Affiche le graphique de convergence comparant les différentes méthodes.
    'histories' est un dictionnaire: {'nom_methode': [liste_des_distances]}
    """
    plt.figure(figsize=(12, 8))
    for method_name, history_data in histories.items():
        plt.plot(history_data, label=method_name.upper())
    
    plt.title("Convergence de l'Algorithme Génétique par Méthode de Croisement")
    plt.xlabel("Génération")
    plt.ylabel("Meilleure Distance Trouvée")
    plt.legend()
    plt.grid(True)
    plt.show()

# -----------------------------------------------------------------------------
# 4. EXÉCUTION DE L'ALGORITHME (MISE À JOUR)
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    POPULATION_SIZE = 150
    GENERATIONS = 300
    CROSSOVER_RATE = 0.9
    MUTATION_RATE = 0.03
    ELITISM_SIZE = 2

    crossover_methods_to_test = ['ordered', 'pmx']
    final_results = {}
    convergence_histories = {} # <--- NOUVEAU : Pour stocker les historiques

    print("--- Problème du Voyageur de Commerce avec Algorithme Génétique ---")
    print("Sélection Fixe : Roulette\n")

    for crossover_type in crossover_methods_to_test:
        print(f"**************** EXÉCUTION AVEC CROISEMENT : {crossover_type.upper()} ****************")
        
        ga = GeneticAlgorithmTSP(
            population_size=POPULATION_SIZE,
            generations=GENERATIONS,
            crossover_rate=CROSSOVER_RATE,
            mutation_rate=MUTATION_RATE,
            crossover_method=crossover_type,
            elitism_size=ELITISM_SIZE
        )

        # Récupérer l'historique
        best_tour, min_distance, history = ga.run()
        
        final_results[crossover_type] = (best_tour, min_distance)
        convergence_histories[crossover_type] = history

        print(f"Distance finale pour '{crossover_type}': {min_distance:.2f}\n")

    # --- Résumé final ---
    print("======================== RÉSUMÉ DES RÉSULTATS ========================")
    best_method_overall = None
    best_dist_overall = float('inf')

    for method, (tour, dist) in final_results.items():
        print(f"  - Méthode '{method.upper()}': Distance = {dist:.2f}")
        if dist < best_dist_overall:
            best_dist_overall = dist
            best_method_overall = method
            
    print(f"\nLa méthode la plus performante a été : '{best_method_overall.upper()}'")
    print("======================================================================")

    # --- Affichage des graphiques ---
    # 1. Afficher le parcours du meilleur résultat global
    best_tour_final, best_dist_final = final_results[best_method_overall]
    plot_tour(best_tour_final, CITIES, f"Meilleur Parcours Trouvé ({best_method_overall.upper()}) - Distance: {best_dist_final:.2f}")

    # 2. Afficher le graphique de convergence comparatif
    plot_convergence_graph(convergence_histories)