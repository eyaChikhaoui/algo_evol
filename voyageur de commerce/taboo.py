import math
import random
import matplotlib.pyplot as plt
from collections import deque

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

# -----------------------------------------------------------------------------
# 2. FONCTIONS DE L'ALGORITHME
# -----------------------------------------------------------------------------

def calculate_distance(city1, city2):
    """Calcule la distance euclidienne entre deux villes."""
    return math.sqrt((city1[0] - city2[0])**2 + (city1[1] - city2[1])**2)

def cost_function(tour, cities_data):
    """Calcule la distance totale d'un parcours."""
    total_distance = 0
    for i in range(len(tour)):
        from_city = tour[i]
        to_city = tour[(i + 1) % len(tour)]
        total_distance += calculate_distance(cities_data[from_city], cities_data[to_city])
    return total_distance

def generate_initial_solution(cities_keys):
    """Génère un parcours initial aléatoire."""
    tour = list(cities_keys)
    random.shuffle(tour)
    return tour

def get_neighborhood(tour):
    """
    Génère l'ensemble du voisinage basé sur le 2-opt swap.
    Retourne une liste de tuples: (voisin, mouvement).
    Un 'mouvement' est la paire d'indices (i, j) utilisée pour le swap.
    """
    neighborhood = []
    tour_length = len(tour)
    for i in range(tour_length):
        for j in range(i + 1, tour_length):
            neighbor = tour[:]
            segment = neighbor[i:j+1]
            segment.reverse()
            neighbor[i:j+1] = segment
            
            move = tuple(sorted((i, j)))
            neighborhood.append((neighbor, move))
    return neighborhood

def tabu_search_tsp(cities, max_iterations, tabu_tenure):
    """
    Fonction principale de l'algorithme de Recherche Tabou pour le PVC.
    """
    # 1. Initialisation
    city_keys = list(cities.keys())
    current_solution = generate_initial_solution(city_keys)
    best_solution = current_solution
    best_cost = cost_function(best_solution, cities)
    
    # La liste tabou stocke les mouvements interdits
    tabu_list = deque(maxlen=tabu_tenure)
    
    print(f"Distance initiale : {best_cost:.2f}")
    print("-" * 30)

    # 2. Boucle principale
    for i in range(max_iterations):
        # 3. Génération et évaluation du voisinage
        neighborhood = get_neighborhood(current_solution)
        best_neighbor = None
        best_neighbor_cost = float('inf')
        best_move = None

        for neighbor, move in neighborhood:
            neighbor_cost = cost_function(neighbor, cities)
            
            # 4. Sélection du meilleur voisin non-tabou (avec critère d'aspiration)
            is_tabu = move in tabu_list
            aspiration_criterion_met = neighbor_cost < best_cost

            if (not is_tabu) or aspiration_criterion_met:
                if neighbor_cost < best_neighbor_cost:
                    best_neighbor = neighbor
                    best_neighbor_cost = neighbor_cost
                    best_move = move
        
        # 5. Mise à jour si un voisin a été trouvé
        if best_neighbor is None:
            print("Arrêt : plus aucun mouvement non-tabou possible.")
            break
            
        current_solution = best_neighbor
        
        # Le mouvement effectué est ajouté à la liste tabou
        if best_move:
            tabu_list.append(best_move)
        
        # 6. Mise à jour de la meilleure solution globale
        if best_neighbor_cost < best_cost:
            best_solution = best_neighbor
            best_cost = best_neighbor_cost
            print(f"Itération {i+1}: Nouvelle meilleure distance ! Dist = {best_cost:.2f}")

    return best_solution, best_cost

def plot_tour(tour, cities, title="Parcours du Voyageur de Commerce"):
    """Fonction pour visualiser le parcours."""
    x_coords = [cities[city][0] for city in tour]
    y_coords = [cities[city][1] for city in tour]
    x_coords.append(cities[tour[0]][0])
    y_coords.append(cities[tour[0]][1])

    plt.figure(figsize=(10, 8))
    plt.plot(x_coords, y_coords, 'o-')
    for city, (x, y) in cities.items():
        plt.text(x, y + 2, city, fontsize=12)
    plt.title(title)
    plt.xlabel("Coordonnée X")
    plt.ylabel("Coordonnée Y")
    plt.grid(True)
    plt.show()

# -----------------------------------------------------------------------------
# 3. EXÉCUTION DE L'ALGORITHME
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    # Paramètres de la recherche tabou
    MAX_ITERATIONS = 200 # Le voisinage est grand, donc moins d'itérations peuvent suffire
    TABU_TENURE = 20     # Durée pendant laquelle un mouvement 2-opt est interdit

    print("--- Problème du Voyageur de Commerce avec Recherche Tabou ---")
    print(f"Nombre de villes : {len(CITIES)}")
    
    # Exécution de l'algorithme
    best_tour, min_distance = tabu_search_tsp(
        CITIES, 
        MAX_ITERATIONS, 
        TABU_TENURE
    )
    
    print("\n--- Optimisation Terminée ---")
    print(f"Meilleure distance trouvée : {min_distance:.2f}")
    print(f"Ordre du parcours : {' -> '.join(best_tour)}")

    # Affichage du graphique du meilleur parcours
    plot_tour(best_tour, CITIES, f"Meilleur Parcours Trouvé (Distance: {min_distance:.2f})")