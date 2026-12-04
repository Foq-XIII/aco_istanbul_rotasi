"""
Karınca Kolonisi Algoritması (ACO) varsayılan parametreleri
ve Geoapify API anahtarı okuma modülü.

NOT (Öğretim Üyesi İçin):
Google Maps Platform, ücretsiz kullanım kotası için dahi aktif faturalandırma hesabı
ve kredi kartı bilgisi zorunlu tuttuğundan, aynı gerçek koordinat (Geocoding API) ve
gerçek karayolu sürüş mesafesi matrisi (Route Matrix API - drive) işlevlerini API
anahtarı güvenliğiyle sağlayan Geoapify API tercih edilmiştir.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ACO varsayılan hiperparametreleri
DEFAULT_NUM_ANTS = 30
DEFAULT_NUM_ITERATIONS = 100
DEFAULT_ALPHA = 1.0          # Feromon izinin ağırlığı
DEFAULT_BETA = 2.5           # Mesafe sezgiselinin (1/d) ağırlığı
DEFAULT_EVAPORATION = 0.5    # Feromon buharlaşma oranı (rho)
DEFAULT_Q = 100.0            # Bırakılacak feromon sabiti
DEFAULT_RANDOM_SEED = 42     # Tekrarlanabilir sonuçlar için isteğe bağlı tohum


def get_geoapify_api_key() -> str:
    """
    Geoapify API anahtarını önce Streamlit secrets üzerinden,
    bulunamazsa .env / ortam değişkenlerinden okur.
    """
    try:
        import streamlit as st
        if "GEOAPIFY_API_KEY" in st.secrets:
            key = st.secrets["GEOAPIFY_API_KEY"].strip()
            if key:
                return key
    except Exception:
        pass

    api_key = os.getenv("GEOAPIFY_API_KEY", "").strip()
    if not api_key:
        raise ValueError(
            "GEOAPIFY_API_KEY bulunamadı! "
            "Lütfen .env dosyasına veya .streamlit/secrets.toml dosyasına Geoapify API anahtarınızı ekleyin."
        )
    return api_key
