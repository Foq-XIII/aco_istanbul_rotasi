"""
İki koordinat arasındaki kuş uçuşu (Haversine) mesafe hesabı.
Gerçek sürüş mesafesi ile karşılaştırma yapmak için kullanılır.
"""

import math
from typing import List, Dict
import numpy as np


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """İki enlem/boylam noktası arasındaki kuş uçuşu mesafeyi kilometre cinsinden döner."""
    earth_radius_km = 6371.0

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(delta_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))
    return earth_radius_km * c


def build_haversine_matrix(locations: List[Dict]) -> np.ndarray:
    """Tüm mekanlar arasındaki kuş uçuşu mesafe matrisini (km) oluşturur."""
    n = len(locations)
    matrix = np.zeros((n, n), dtype=float)

    for i in range(n):
        for j in range(n):
            if i != j:
                matrix[i, j] = haversine_km(
                    locations[i]["lat"],
                    locations[i]["lng"],
                    locations[j]["lat"],
                    locations[j]["lng"],
                )
    return matrix
