"""
Senaryo 6: İstanbul'da 1 günde gezilecek 15 tarihi mekanın listesi
ve Geoapify Geocoding API ile gerçek koordinat/adreslerinin çekilmesi.
"""

from typing import List, Dict
import requests

GEOAPIFY_GEOCODE_URL = "https://api.geoapify.com/v1/geocode/search"

# Karayolu erişimi olan 15 gerçek İstanbul tarihi mekanı
ISTANBUL_TARIHI_MEKANLAR: List[str] = [
    "Topkapı Sarayı, Fatih, İstanbul",
    "Ayasofya Camii, Fatih, İstanbul",
    "Sultanahmet Camii, Fatih, İstanbul",
    "Yerebatan Sarnıcı, Fatih, İstanbul",
    "Kapalıçarşı, Fatih, İstanbul",
    "Mısır Çarşısı, Fatih, İstanbul",
    "Süleymaniye Camii, Fatih, İstanbul",
    "Kariye Camii, Fatih, İstanbul",
    "Yedikule Hisarı, Fatih, İstanbul",
    "Eyüp Sultan Camii, Eyüpsultan, İstanbul",
    "Galata Kulesi, Beyoğlu, İstanbul",
    "Dolmabahçe Sarayı, Beşiktaş, İstanbul",
    "Ortaköy Camii, Beşiktaş, İstanbul",
    "Rumeli Hisarı, Sarıyer, İstanbul",
    "Beylerbeyi Sarayı, Üsküdar, İstanbul",
]


def fetch_location_coordinates(api_key: str, places: List[str] = None) -> List[Dict]:
    """
    Verilen mekan isimlerinin gerçek enlem, boylam ve adres bilgilerini
    Geoapify Geocoding API kullanarak getirir.
    """
    if places is None:
        places = ISTANBUL_TARIHI_MEKANLAR

    locations = []

    for place_query in places:
        params = {
            "text": place_query,
            "lang": "tr",
            "filter": "countrycode:tr",
            "bias": "proximity:28.9784,41.0082",  # İstanbul merkez önceliği
            "limit": 1,
            "format": "json",
            "apiKey": api_key,
        }

        response = requests.get(GEOAPIFY_GEOCODE_URL, params=params, timeout=20)
        response.raise_for_status()
        data = response.json()

        results = data.get("results", [])
        if not results:
            raise ValueError(f"Geoapify Geocoding API şu mekanı bulamadı: {place_query}")

        best_match = results[0]
        short_name = place_query.split(",")[0].strip()

        locations.append(
            {
                "name": short_name,
                "query": place_query,
                "address": best_match.get("formatted", place_query),
                "lat": float(best_match["lat"]),
                "lng": float(best_match["lon"]),
            }
        )

    return locations
