"""
Geoapify Route Matrix API ile mekanlar arası gerçek araç sürüş mesafesi (km)
ve sürüş süresi (dk) matrislerini oluşturan yardımcı modül.
"""

from typing import List, Dict, Tuple
import numpy as np
import requests

GEOAPIFY_MATRIX_URL = "https://api.geoapify.com/v1/routematrix"


def build_driving_matrices(
    api_key: str,
    locations: List[Dict],
) -> Tuple[np.ndarray, np.ndarray]:
    """
    Geoapify Route Matrix API ('drive' modu) kullanarak N x N boyutunda:
      - distance_matrix (kilometre)
      - duration_matrix (dakika)
    matrislerini oluşturur.
    """
    n = len(locations)
    # Geoapify Route Matrix API koordinatları [boylam, enlem] sırasında bekler
    points = [{"location": [loc["lng"], loc["lat"]]} for loc in locations]

    payload = {
        "mode": "drive",
        "sources": points,
        "targets": points,
    }

    response = requests.post(
        GEOAPIFY_MATRIX_URL,
        params={"apiKey": api_key},
        json=payload,
        headers={"Content-Type": "application/json"},
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    matrix_rows = data.get("sources_to_targets")
    if not matrix_rows or len(matrix_rows) != n:
        raise RuntimeError(f"Geoapify Route Matrix API beklenmeyen yanıt döndürdü: {data}")

    distance_matrix = np.zeros((n, n), dtype=float)
    duration_matrix = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(n):
            if i == j:
                distance_matrix[i, j] = 0.0
                duration_matrix[i, j] = 0.0
                continue

            cell = matrix_rows[i][j]
            dist_m = cell.get("distance")
            time_s = cell.get("time")

            if dist_m is None or time_s is None:
                raise ValueError(
                    f"Karayolu rotası hesaplanamadı: {locations[i]['name']} -> {locations[j]['name']}"
                )

            # Metre -> Kilometre ve Saniye -> Dakika dönüşümü
            distance_matrix[i, j] = float(dist_m) / 1000.0
            duration_matrix[i, j] = float(time_s) / 60.0

    return distance_matrix, duration_matrix


def calculate_tour_total(tour: List[int], matrix: np.ndarray) -> float:
    """Verilen tur sırasına göre toplam mesafeyi veya süreyi hesaplar."""
    total = 0.0
    for idx in range(len(tour) - 1):
        total += matrix[tour[idx], tour[idx + 1]]
    return float(total)
