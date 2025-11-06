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
# 2. CLASSE DE L'ALGORITHME GÉNÉTIQUE POUR LE PVC
# -----------------------------------------------------------------------------

class GeneticAlgorithmTSP:
    def __init__(self, population_size, generations, crossover_rate, mutation_rate, elitism_size=1):
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.elitism_size = elitism_size
        self.population = []

    # --- Fonctions de base de l'AG ---
    
    def _create_individual(self):
        """ Crée un chromosome : une permutation aléatoire des villes. """
        return random.sample(CITY_NAMES, len(CITY_NAMES))

    def _calculate_tour_distance(self, tour):
        """ Calcule la distance totale d'un parcours (le coût). """
        total_distance = 0
        for i in range(len(tour)):
            from_city = tour[i]
            to_city = tour[(i + 1) % len(tour)]
            coord1 = CITIES[from_city]
            coord2 = CITIES[to_city]
            total_distance += math.sqrt((coord1[0] - coord2[0])**2 + (coord1[1] - coord2[1])**2)
        return total_distance

    def _calculate_fitness(self, individual):
        """ Calcule la fitness (1 / distance). """
        distance = self._calculate_tour_distance(individual)
        return 1.0 / distance if distance != 0 else 0

    def _initialize_population(self):
        self.population = [self._create_individual() for _ in range(self.population_size)]

    # --- Méthode de SÉLECTION PAR RANG ---
    def _rank_selection(self, population_with_fitness):
        sorted_population = sorted(population_with_fitness, key=lambda x: x[1], reverse=True)
        rank_sum = sum(range(1, len(sorted_population) + 1))
        selection_probs = [(len(sorted_population) - i) / rank_sum for i in range(len(sorted_population))]
        
        pick = random.uniform(0, 1)
        current = 0
        for i, (individual, _) in enumerate(sorted_population):
            current += selection_probs[i]
            if current > pick:
                return individual
        return sorted_population[-1][0] # Fallback

    # --- Méthode de CROISEMENT ORDONNÉ (ORDERED CROSSOVER - OX1) ---
    def _ordered_crossover(self, parent1, parent2):
        """
        C'est un croisement qui préserve la nature de permutation du chromosome.
        """
        size = len(parent1)
        child = [None] * size
        
        # 1. Choisir une sous-séquence aléatoire du parent 1
        start, end = sorted(random.sample(range(size), 2))
        
        # 2. Copier cette sous-séquence dans l'enfant
        child[start:end] = parent1[start:end]
        
        # 3. Remplir le reste de l'enfant avec les gènes du parent 2
        parent2_genes = [item for item in parent2 if item not in child]
        
        # Remplir les gènes restants
        child_idx = 0
        for gene in parent2_genes:
            while child_idx < size and child[child_idx] is not None:
                child_idx += 1
            if child_idx < size:
                child[child_idx] = gene
        
        return child
        
    # --- Méthode de MUTATION PAR ÉCHANGE (SWAP MUTATION) ---
    def _mutate(self, individual):
        """
        Échange deux villes au hasard. Cela garantit que le chromosome reste une permutation valide.
        """
        if random.random() < self.mutation_rate:
            idx1, idx2 = random.sample(range(len(individual)), 2)
            individual[idx1], individual[idx2] = individual[idx2], individual[idx1]
        return individual

    # --- Boucle Principale de l'Algorithme ---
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
                print(f"Gen {generation+1}: Nouvelle meilleure distance = {1/best_fitness_overall:.2f}")

            new_population = []
            
            # Élitism
            for i in range(self.elitism_size):
                new_population.append(pop_with_fitness[i][0])
            
            while len(new_population) < self.population_size:
                parent1 = self._rank_selection(pop_with_fitness)
                parent2 = self._rank_selection(pop_with_fitness)
                
                if random.random() < self.crossover_rate:
                    child = self._ordered_crossover(parent1, parent2)
                else:
                    child = parent1[:]
                
                new_population.append(self._mutate(child))

            self.population = new_population
        
        final_distance = self._calculate_tour_distance(best_solution_overall)
        return best_solution_overall, final_distance

# -----------------------------------------------------------------------------
# 3. EXÉCUTION DE L'ALGORITHME
# -----------------------------------------------------------------------------

def plot_tour(tour, cities_data, title):
    x_coords = [cities_data[city][0] for city in tour]
    y_coords = [cities_data[city][1] for city in tour]
    x_coords.append(cities_data[tour[0]][0])
    y_coords.append(cities_data[tour[0]][1])

    plt.figure(figsize=(10, 8))
    plt.plot(x_coords, y_coords, 'o-')
    for city, (x, y) in cities_data.items():
        plt.text(x, y + 2, city, fontsize=12)
    plt.title(title)
    plt.grid(True)
    plt.show()

if __name__ == "__main__":
    # --- PARAMÈTRES DE L'AG ---
    POPULATION_SIZE = 100
    GENERATIONS = 300
    CROSSOVER_RATE = 0.9
    MUTATION_RATE = 0.05
    ELITISM_SIZE = 2

    print("--- Problème du Voyageur de Commerce avec Algorithme Génétique ---")
    print("Sélection: Rang, Croisement: Ordonné (OX1)\n")

    ga = GeneticAlgorithmTSP(
        population_size=POPULATION_SIZE,
        generations=GENERATIONS,
        crossover_rate=CROSSOVER_RATE,
        mutation_rate=MUTATION_RATE,
        elitism_size=ELITISM_SIZE
    )

    best_tour, min_distance = ga.run()

    print("\n--- Optimisation Terminée ---")
    print(f"Meilleure distance trouvée : {min_distance:.2f}")
    print(f"Ordre du parcours : {' -> '.join(best_tour)}")

    plot_tour(best_tour, CITIES, f"Meilleur Parcours (Distance: {min_distance:.2f})")