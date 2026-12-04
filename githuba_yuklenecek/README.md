# İstanbul 15 Tarihi Mekan Gezi Rotası Optimizasyonu (ACO)

Bu proje, **Senaryo 6** kapsamında İstanbul'da 1 günde gezilecek 15 tarihi mekan için en kısa sürüş rotasını **Karınca Kolonisi Algoritması (Ant Colony Optimization - ACO)** ve **Geoapify API** kullanarak optimize eden Python & Streamlit uygulamasıdır.

**Öğrenci:** Eray Selçuk ERNA  
**Okul Numarası:** 2212729006

## API Tercihi Hakkında Not
Google Maps Platform, ücretsiz kullanım hakkı için dahi aktif faturalandırma hesabı ve kredi kartı bilgisi zorunlu kılmaktadır. Bu nedenle projede aynı şekilde **API anahtarı doğrulaması** ile çalışan, gerçek adres/koordinat (**Geocoding API**) ve gerçek karayolu sürüş mesafesi matrisi (**Route Matrix API - `drive`**) sunan **Geoapify API** kullanılmıştır. API anahtarı güvenliği `.env` / `.streamlit/secrets.toml` ve `.gitignore` ile ödev isterlerine uygun şekilde sağlanmıştır.

## Proje Klasör Yapısı
```text
aco_istanbul_rotasi/
├── main.py                    # Streamlit ana uygulama dosyası
├── config.py                  # ACO varsayılan parametre ayarları ve API okuyucu
├── requirements.txt           # Gerekli kütüphaneler
├── .gitignore                 # Gizli dosya (.env, secrets.toml) ve figure/ koruması
├── .env.example               # Örnek ortam değişkeni şablonu
├── data/
│   └── coordinates.py         # 15 tarihi mekan listesi ve Geocoding API sorgusu
├── core/
│   ├── haversine.py           # Karşılaştırma amaçlı kuş uçuşu mesafe hesabı
│   ├── matrix_utils.py        # Route Matrix API ile gerçek sürüş mesafesi matrisi
│   └── ant_algorithm.py       # Karınca Kolonisi Algoritması (ACO)
├── visual/
│   └── plotting.py            # Folium harita ve Matplotlib yakınsama grafikleri
└── aco_istanbul_teslim.ipynb  # Ödev teslim Jupyter Notebook dosyası
```

## Kurulum ve Çalıştırma

1. Repoyu klonlayın ve proje dizinine geçin:
   ```bash
   git clone https://github.com/Foq-XIII/aco_istanbul_rotasi.git
   cd aco_istanbul_rotasi
   ```

2. Sanal ortam oluşturup bağımlılıkları kurun:
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\pip install -r requirements.txt
   # Linux/macOS:
   # source .venv/bin/activate && pip install -r requirements.txt
   ```

3. [myprojects.geoapify.com](https://myprojects.geoapify.com/) üzerinden ücretsiz bir API anahtarı alın ve proje kök dizininde `.env` dosyası oluşturun:
   ```env
   GEOAPIFY_API_KEY=kendi_api_anahtariniz
   ```
   > `.env`, `.streamlit/secrets.toml` ve `figure/` klasörleri `.gitignore` içindedir, GitHub'a yüklenmez.

4. Streamlit uygulamasını başlatın:
   ```bash
   # Windows PowerShell:
   .\.venv\Scripts\python -m streamlit run main.py
   # Linux/macOS:
   # streamlit run main.py
   ```
