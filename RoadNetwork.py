
from collections import defaultdict

from TimeOfDay import TimeOfDay
import heapq
from math import inf

from typing import Dict, List, Tuple
import csv
import logging


logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

class RoadNetwork:
    def __init__(self) -> None:
        self.graph = defaultdict(dict)

    def build_graph(self, filename : str, time_of_day : TimeOfDay) -> None:

        try:
            with open(filename, 'r') as csvfile:
                csvreader = csv.reader(csvfile)

                headers = next(csvreader)

                for line_num, row in enumerate(csvreader, start = 2):
                    if len(row) < 6:
                        continue
                    
                    node_a, node_b = row[0].strip(), row[1].strip()

                    try:
                        weight = float(row[time_of_day.col_index]) * time_of_day.multiplier
                    except ValueError:
                        logging.warning(f"Error of reading of the row in pos {line_num}, I pass it")
                        continue
                        
                    self.graph[node_a][node_b] = weight
                    self.graph[node_b][node_a] = weight
        except FileNotFoundError:
            logging.error(f"File {filename} not found")
        
    def find_shortest_way(self, start_node : str, end_node : str):
        if start_node not in self.graph or end_node not in self.graph:
            logging.error(f"The crossroad doesn't exist")
            return float('inf'), []
        
        distances = {node: float('inf') for node in self.graph}
        distances[start_node] = 0

        previous_nodes: dict = {node: None for node in self.graph}

        priority_queue = [(0, start_node)]

        while priority_queue:
            current_distance , current_node = heapq.heappop(priority_queue)

            if current_node == end_node:
                break
            
            if current_distance > distances[current_node]:
                continue

            for neighbor, weight in self.graph[current_node].items():
                distance = current_distance + weight

                if distance < distances[neighbor]:
                    distances[neighbor] = distance
                    previous_nodes[neighbor] = current_node

                    heapq.heappush(priority_queue, (distance, neighbor))
                
        path = []
        current = end_node

        while current is not None:
            path.append(current)
            current = previous_nodes[current]


        path.reverse()

        if len(path) == 1 and start_node != end_node:
            return float('inf'), []

        return distances[end_node], path
    
    def find_main_arteries(self, start : str) -> Tuple[List[Tuple[str, str]], float]:
        visited = set()
        visited.add(start)
        priority_queue = []
        mst_edges = []
        total_cost = 0

        for neighbor, weight in self.graph[start].items():
            heapq.heappush(priority_queue, (weight, start, neighbor))

        while priority_queue:
            weight, u, v = heapq.heappop(priority_queue)
            if v not in visited:
                visited.add(v)
                mst_edges.append((u,v))
                total_cost += weight
                for neighbor, weight in self.graph[v].items():
                    if neighbor not in visited:
                        heapq.heappush(priority_queue, (weight, v, neighbor))
        return mst_edges, total_cost
