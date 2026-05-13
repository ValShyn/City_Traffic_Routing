import time
import random
import numpy as np
import matplotlib.pyplot as plt
from RoadNetwork import RoadNetwork, TimeOfDay

# --- GŁÓWNY SKRYPT POMIAROWY (POŁĄCZONY) ---
def run_combined_benchmark():
    files = ['city_small.csv', 'city_mid.csv', 'city_big.csv']
    times_of_day = list(TimeOfDay)
    
    # Struktury danych na wyniki
    data_prim = {tod.name: [] for tod in times_of_day}
    data_dijkstra = {tod.name: [] for tod in times_of_day}

    # Ustawiamy ziarno dla powtarzalności wyboru węzłów
    random.seed(42)

    print(f"{'Algorytm':<10} | {'Plik':<15} | {'Pora':<10} | {'Czas [s]':<12}")
    print("-" * 55)

    for filename in files:
        # Budujemy graf raz na plik, by wybrać węzły
        temp_net = RoadNetwork()
        temp_net.build_graph(filename, TimeOfDay.RANO)
        nodes = list(temp_net.graph.keys())
        
        # Wybór węzłów dla Dijkstry (A -> B)
        start_node = random.choice(nodes)
        end_node = random.choice(nodes)
        while end_node == start_node:
            end_node = random.choice(nodes)
            
        # Węzeł startowy dla Prima
        first_node = nodes[0]

        for tod in times_of_day:
            net = RoadNetwork()
            net.build_graph(filename, tod)
            
            # --- POMIAR PRIMA ---
            # 20 powtórzeń dla stabilności
            iter_prim = 20
            start_t = time.perf_counter()
            for _ in range(iter_prim):
                net.find_main_arteries(first_node)
            avg_prim = (time.perf_counter() - start_t) / iter_prim
            data_prim[tod.name].append(avg_prim)
            print(f"{'Prim':<10} | {filename:<15} | {tod.name:<10} | {avg_prim:.6f}")

            # --- POMIAR DIJKSTRY ---
            # 50 powtórzeń (jest szybsza)
            iter_dijkstra = 50
            start_t = time.perf_counter()
            for _ in range(iter_dijkstra):
                net.find_shortest_way(start_node, end_node)
            avg_dijkstra = (time.perf_counter() - start_t) / iter_dijkstra
            data_dijkstra[tod.name].append(avg_dijkstra)
            print(f"{'Dijkstra':<10} | {filename:<15} | {tod.name:<10} | {avg_dijkstra:.6f}")
        print() # Odstęp po każdym mieście

    # --- GENEROWANIE POŁĄCZONEGO WYKRESU (Subplots) ---
    fig, axes = plt.subplots(1, 2, figsize=(18, 7))
    
    x = np.arange(len(files))
    width = 0.2
    colors = {'RANO': '#3498db', 'POPOLUDNIE': '#e67e22', 'WIECZOR': '#2ecc71', 'NOC': '#9b59b6'}
    
    # Funkcja pomocnicza do rysowania słupków na zadanej osi
    def draw_bars(ax, data_dict, title_text):
        for i, tod in enumerate(times_of_day):
            pos = x + (i - len(times_of_day)/2 + 0.5) * width
            bars = ax.bar(pos, data_dict[tod.name], width, label=tod.name, color=colors.get(tod.name))
            
            # Dodajemy etykiety nad słupkami (w formacie naukowym)
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.1e}', ha='center', va='bottom', fontsize=8, rotation=30)
        
        # Ustawienia wspólne dla obu osi
        ax.set_yscale('log') # Skala logarytmiczna dla obu
        ax.set_xticks(x)
        ax.set_xticklabels(['Small', 'Mid', 'Big'])
        ax.set_ylabel('Czas wykonania [s] (Skala logarytmiczna)', fontweight='bold')
        ax.set_title(title_text, fontsize=13)
        ax.grid(True, which="both", ls="--", alpha=0.3)
        ax.legend(title="Pora dnia", loc='upper left')

    # Rysujemy oba grafy
    draw_bars(axes[0], data_prim, 'Wydajność algorytmu Prima (MST)')
    draw_bars(axes[1], data_dijkstra, 'Wydajność algorytmu Dijkstry (Najkrótsza Droga)')

    plt.tight_layout()
    plt.savefig('combined_benchmark_results.png', dpi=300)
    plt.show()

if __name__ == '__main__':
    run_combined_benchmark()