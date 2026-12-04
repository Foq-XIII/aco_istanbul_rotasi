"""
Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO) uygulaması.
Asimetrik sürüş mesafesi matrislerini (tek yönlü yollar, köprü geçişleri vb.)
doğrudan destekler.
"""

from typing import List, Dict, Optional
import numpy as np


class AntColonyOptimizer:
    def __init__(
        self,
        distance_matrix: np.ndarray,
        num_ants: int = 30,
        num_iterations: int = 100,
        alpha: float = 1.0,
        beta: float = 2.5,
        evaporation_rate: float = 0.5,
        q: float = 100.0,
        start_index: int = 0,
        random_seed: Optional[int] = None,
    ):
        self.distance_matrix = np.array(distance_matrix, dtype=float)
        self.num_nodes = self.distance_matrix.shape[0]
        self.num_ants = num_ants
        self.num_iterations = num_iterations
        self.alpha = alpha
        self.beta = beta
        self.evaporation_rate = evaporation_rate
        self.q = q
        self.start_index = start_index
        self.rng = np.random.default_rng(random_seed)

        # Başlangıç feromon matrisi (tüm kenarlara eşit başlangıç feromonu)
        self.pheromone = np.ones((self.num_nodes, self.num_nodes), dtype=float)

        # Sezgisel bilgi matrisi (eta_ij = 1 / mesafe_ij)
        self.visibility = np.zeros((self.num_nodes, self.num_nodes), dtype=float)
        for i in range(self.num_nodes):
            for j in range(self.num_nodes):
                if i != j:
                    dist = max(self.distance_matrix[i, j], 1e-6)
                    self.visibility[i, j] = 1.0 / dist

    def _select_next_node(self, current_node: int, unvisited: List[int]) -> int:
        """
        Karıncanın mevcut konumundan ziyaret edilmemiş mekanlara geçiş olasılıklarını
        hesaplar ve rulet tekerleği (olasılıksal seçim) ile sonraki durağı seçer.
        """
        pheromones = self.pheromone[current_node, unvisited] ** self.alpha
        heuristics = self.visibility[current_node, unvisited] ** self.beta
        weights = pheromones * heuristics

        total_weight = np.sum(weights)
        if total_weight <= 0.0 or not np.isfinite(total_weight):
            probabilities = np.ones(len(unvisited)) / len(unvisited)
        else:
            probabilities = weights / total_weight

        chosen_idx = self.rng.choice(len(unvisited), p=probabilities)
        return unvisited[chosen_idx]

    def _construct_tour(self) -> List[int]:
        """Tek bir karınca için tüm mekanları gezip başlangıca dönen kapalı tur üretir."""
        tour = [self.start_index]
        unvisited = [i for i in range(self.num_nodes) if i != self.start_index]
        current = self.start_index

        while unvisited:
            next_node = self._select_next_node(current, unvisited)
            tour.append(next_node)
            unvisited.remove(next_node)
            current = next_node

        # Başlangıç noktasına geri dönüş (kapalı tur)
        tour.append(self.start_index)
        return tour

    def _tour_length(self, tour: List[int]) -> float:
        """Bir turun toplam sürüş mesafesini (km) hesaplar."""
        length = 0.0
        for i in range(len(tour) - 1):
            length += self.distance_matrix[tour[i], tour[i + 1]]
        return float(length)

    def _update_pheromones(self, ant_tours: List[List[int]], ant_lengths: List[float]) -> None:
        """
        Mevcut feromonları buharlaştırır ve her karıncanın geçtiği yönlü kenarlara
        tur kalitesiyle ters orantılı (Q / L_k) yeni feromon ekler.
        """
        self.pheromone *= (1.0 - self.evaporation_rate)

        for tour, length in zip(ant_tours, ant_lengths):
            deposit = self.q / max(length, 1e-6)
            for i in range(len(tour) - 1):
                u, v = tour[i], tour[i + 1]
                self.pheromone[u, v] += deposit

        self.pheromone = np.maximum(self.pheromone, 1e-10)

    def run(self) -> Dict:
        """ACO algoritmasını belirlenen iterasyon sayısı kadar çalıştırır."""
        best_tour: List[int] = []
        best_distance = float("inf")

        best_history: List[float] = []
        iter_best_history: List[float] = []

        for _ in range(self.num_iterations):
            ant_tours = []
            ant_lengths = []

            for _ in range(self.num_ants):
                tour = self._construct_tour()
                length = self._tour_length(tour)
                ant_tours.append(tour)
                ant_lengths.append(length)

                if length < best_distance:
                    best_distance = length
                    best_tour = tour

            self._update_pheromones(ant_tours, ant_lengths)

            iter_best_history.append(min(ant_lengths))
            best_history.append(best_distance)

        return {
            "best_tour": best_tour,
            "best_distance": best_distance,
            "best_history": best_history,
            "iter_best_history": iter_best_history,
        }
