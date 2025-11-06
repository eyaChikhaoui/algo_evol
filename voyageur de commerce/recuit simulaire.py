import math
import random
import matplotlib.pyplot as plt

# -----------------------------------------------------------------------------
# 1. DÉFINITION DU PROBLÈME
# -----------------------------------------------------------------------------

# Villes définies par un dictionnaire : {nom_ville: (coordonnée_x, coordonnée_y)}
# Vous pouvez ajouter, supprimer ou modifier les villes ici.
CITIES = {
    'A': (60, 200), 'B': (180, 200), 'C': (80, 180), 'D': (140, 180),
    'E': (20, 160), 'F': (100, 160), 'G': (200, 160), 'H': (140, 140),
    'I': (40, 120), 'J': (100, 120), 'K': (180, 100), 'L': (60, 80),
    'M': (120, 80), 'N': (180, 60), 'O': (20, 40), 'P': (100, 40),
    'Q': (200, 40), 'R': (20, 20), 'S': (60, 20), 'T': (160, 20)
}

# -----------------------------------------------------------------------------
# 2. FONCTIONS DE L'ALGORITHME
# -----------------------------------------------------------------------------

def calculate_distance(city1, city2):
    """Calcule la distance euclidienne entre deux villes."""
    return math.sqrt((city1[0] - city2[0])**2 + (city1[1] - city2[1])**2)

def cost_function(tour, cities_data):
    """Calcule la distance totale d'un parcours (le coût)."""
    total_distance = 0
    num_cities = len(tour)
    for i in range(num_cities):
        from_city = tour[i]
        # La ville suivante, ou la première si on est à la fin du tour
        to_city = tour[(i + 1) % num_cities]
        total_distance += calculate_distance(cities_data[from_city], cities_data[to_city])
    return total_distance

def generate_initial_solution(cities_keys):
    """Génère un parcours initial en mélangeant la liste des villes."""
    tour = list(cities_keys)
    random.shuffle(tour)
    return tour

def generate_neighbor_solution(tour):
    """
    Génère une solution voisine en utilisant l'opérateur 2-opt swap.
    Cela consiste à inverser un segment aléatoire du parcours.
    """
    neighbor = tour[:]
    # Choisir deux indices distincts i et j
    i, j = sorted(random.sample(range(len(tour)), 2))
    
    # Inverser le segment entre i et j (inclusif de i, exclusif de j)
    segment_to_reverse = neighbor[i:j]
    segment_to_reverse.reverse()
    neighbor[i:j] = segment_to_reverse
    
    return neighbor

def simulated_annealing_tsp(cities, initial_temp, final_temp, alpha):
    """
    Fonction principale de l'algorithme du Recuit Simulé pour le PVC.
    """
    # 1. Génération de la solution initiale
    city_keys = list(cities.keys())
    current_solution = generate_initial_solution(city_keys)
    current_cost = cost_function(current_solution, cities)
    
    best_solution = current_solution
    best_cost = current_cost
    
    temp = initial_temp
    
    print(f"Distance initiale : {current_cost:.2f}")
    print("-" * 30)

    # 2. Boucle principale
    while temp > final_temp:
        # 3. Génération d'un voisin
        neighbor_solution = generate_neighbor_solution(current_solution)
        neighbor_cost = cost_function(neighbor_solution, cities)
        
        # 4. Calcul de la différence de coût
        delta_cost = neighbor_cost - current_cost
        
        # 5. Décision d'accepter la nouvelle solution
        if delta_cost < 0 or random.random() < math.exp(-delta_cost / temp):
            current_solution = neighbor_solution
            current_cost = neighbor_cost
            
            if current_cost < best_cost:
                best_solution = current_solution
                best_cost = current_cost
    
        # 6. Refroidissement
        temp *= alpha
        
    return best_solution, best_cost

def plot_tour(tour, cities, title="Parcours du Voyageur de Commerce"):
    """Fonction pour visualiser le parcours."""
    x_coords = [cities[city][0] for city in tour]
    y_coords = [cities[city][1] for city in tour]

    # Boucler le parcours pour le tracé
    x_coords.append(cities[tour[0]][0])
    y_coords.append(cities[tour[0]][1])

    plt.figure(figsize=(10, 8))
    plt.plot(x_coords, y_coords, 'o-', label='Parcours')
    
    # Annoter les points
    for city, (x, y) in cities.items():
        plt.text(x, y + 2, city, fontsize=12)

    plt.title(title)
    plt.xlabel("Coordonnée X")
    plt.ylabel("Coordonnée Y")
    plt.grid(True)
    plt.legend()
    plt.show()

# -----------------------------------------------------------------------------
# 3. EXÉCUTION DE L'ALGORITHME
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # Paramètres du recuit simulé
    INITIAL_TEMPERATURE = 10000
    FINAL_TEMPERATURE = 0.1
    ALPHA = 0.999 # Refroidissement lent pour de meilleurs résultats

    print("--- Problème du Voyageur de Commerce avec Recuit Simulé ---")
    print(f"Nombre de villes : {len(CITIES)}")
    
    # Exécution de l'algorithme
    best_tour, min_distance = simulated_annealing_tsp(
        CITIES, 
        INITIAL_TEMPERATURE, 
        FINAL_TEMPERATURE, 
        ALPHA
    )
    
    print("\n--- Optimisation Terminée ---")
    print(f"Meilleure distance trouvée : {min_distance:.2f}")
    print(f"Ordre du parcours : {' -> '.join(best_tour)}")

    # Affichage du graphique du meilleur parcours
    plot_tour(best_tour, CITIES, f"Meilleur Parcours Trouvé (Distance: {min_distance:.2f})")