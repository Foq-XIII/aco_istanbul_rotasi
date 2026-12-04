"""
Senaryo 6: İstanbul 15 Tarihi Mekan Gezi Rotası Optimizasyonu
Streamlit Arayüzü - Karınca Kolonisi Algoritması (ACO) & Geoapify API
"""

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st
from streamlit_folium import st_folium

import config
from data.coordinates import ISTANBUL_TARIHI_MEKANLAR, fetch_location_coordinates
from core.haversine import build_haversine_matrix
from core.matrix_utils import build_driving_matrices, calculate_tour_total
from core.ant_algorithm import AntColonyOptimizer
from visual.plotting import create_route_map, plot_convergence, plot_static_route


st.set_page_config(
    page_title="İstanbul Tarihi Mekan Tur Optimizasyonu (ACO)",
    layout="wide",
)


@st.cache_data(show_spinner=False)
def load_real_geoapify_data(api_key: str):
    """
    Geoapify API verilerini çeker ve önbelleğe alır.
    Parametre değiştirildiğinde tekrar API isteği atılmasını engeller.
    """
    locations = fetch_location_coordinates(api_key, ISTANBUL_TARIHI_MEKANLAR)
    driving_dist_km, driving_dur_min = build_driving_matrices(api_key, locations)
    haversine_km = build_haversine_matrix(locations)
    return locations, driving_dist_km, driving_dur_min, haversine_km


def main():
    st.title("İstanbul 15 Tarihi Mekan Gezi Rotası Optimizasyonu")
    st.caption(
        "Senaryo 6 | Karınca Kolonisi Algoritması (ACO) ve Geoapify API (Gerçek Sürüş Mesafesi)"
    )

    try:
        api_key = config.get_geoapify_api_key()
    except ValueError as err:
        st.error(str(err))
        st.info(
            "Proje kök dizininde `.env` veya `.streamlit/secrets.toml` dosyası oluşturup "
            "`GEOAPIFY_API_KEY` değerini tanımladıktan sonra sayfayı yenileyin."
        )
        st.stop()

    with st.spinner("Geoapify API üzerinden 15 tarihi mekanın koordinatları ve sürüş mesafeleri alınıyor..."):
        try:
            locations, dist_matrix, dur_matrix, haversine_matrix = load_real_geoapify_data(api_key)
        except Exception as exc:
            st.error(f"Geoapify API veri çekme hatası: {exc}")
            st.stop()

    st.sidebar.header("ACO Parametre Ayarları")

    place_names = [loc["name"] for loc in locations]
    start_place = st.sidebar.selectbox("Başlangıç / Bitiş Mekanı", place_names, index=0)
    start_index = place_names.index(start_place)

    num_ants = st.sidebar.slider("Karınca Sayısı", min_value=5, max_value=100, value=config.DEFAULT_NUM_ANTS, step=5)
    num_iterations = st.sidebar.slider(
        "İterasyon Sayısı", min_value=10, max_value=300, value=config.DEFAULT_NUM_ITERATIONS, step=10
    )
    alpha = st.sidebar.slider("Alfa (α - Feromon Önemi)", min_value=0.1, max_value=5.0, value=config.DEFAULT_ALPHA, step=0.1)
    beta = st.sidebar.slider("Beta (β - Mesafe Önemi)", min_value=0.1, max_value=5.0, value=config.DEFAULT_BETA, step=0.1)
    evaporation = st.sidebar.slider(
        "Buharlaşma Oranı (ρ)", min_value=0.05, max_value=0.95, value=config.DEFAULT_EVAPORATION, step=0.05
    )
    q_value = st.sidebar.number_input("Feromon Sabiti (Q)", min_value=1.0, max_value=1000.0, value=config.DEFAULT_Q, step=10.0)
    use_fixed_seed = st.sidebar.checkbox("Sabit rastgele tohum (seed=42) kullan", value=False)

    run_button = st.sidebar.button("Optimum Rotayı Hesapla", type="primary", use_container_width=True)

    st.sidebar.markdown("---")
    st.sidebar.caption(
        "API Notu: Google Maps API faturalandırma için kredi kartı zorunlu tuttuğundan, "
        "aynı gerçek sürüş mesafesi ve geocoding verilerini sağlayan Geoapify API kullanılmıştır."
    )

    with st.expander("15 Tarihi Mekan ve Geoapify Koordinatları", expanded=False):
        loc_df = pd.DataFrame(
            [
                {
                    "No": i + 1,
                    "Mekan": loc["name"],
                    "Enlem (Lat)": round(loc["lat"], 6),
                    "Boylam (Lng)": round(loc["lng"], 6),
                    "API Adresi": loc["address"],
                }
                for i, loc in enumerate(locations)
            ]
        )
        st.dataframe(loc_df, use_container_width=True, hide_index=True)

    if run_button or "aco_result" not in st.session_state:
        optimizer = AntColonyOptimizer(
            distance_matrix=dist_matrix,
            num_ants=num_ants,
            num_iterations=num_iterations,
            alpha=alpha,
            beta=beta,
            evaporation_rate=evaporation,
            q=q_value,
            start_index=start_index,
            random_seed=config.DEFAULT_RANDOM_SEED if use_fixed_seed else None,
        )
        with st.spinner("Karınca Kolonisi Algoritması en kısa rotayı arıyor..."):
            st.session_state["aco_result"] = optimizer.run()

    result = st.session_state["aco_result"]
    best_tour = result["best_tour"]
    best_distance_km = result["best_distance"]
    total_duration_min = calculate_tour_total(best_tour, dur_matrix)
    total_haversine_km = calculate_tour_total(best_tour, haversine_matrix)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("En Kısa Sürüş Mesafesi", f"{best_distance_km:.2f} km")
    col2.metric("Tahmini Araç Süresi", f"{total_duration_min:.0f} dk")
    col3.metric("Kuş Uçuşu Karşılığı", f"{total_haversine_km:.2f} km")
    col4.metric("Ziyaret Edilen Mekan", f"{len(locations)} durak")

    st.divider()

    map_col, chart_col = st.columns([1.25, 1.0])

    with map_col:
        st.subheader("En Kısa Gezi Rotası (Harita)")
        route_map = create_route_map(locations, best_tour)
        st_folium(route_map, width=None, height=500, returned_objects=[])
        static_fig = plot_static_route(locations, best_tour, save_path="figure/rota.png")
        plt.close(static_fig)

    with chart_col:
        st.subheader("İterasyonlara Göre Mesafe Değişimi")
        conv_fig = plot_convergence(
            result["best_history"],
            result["iter_best_history"],
            save_path="figure/convergence.png",
        )
        st.pyplot(conv_fig, use_container_width=True)
        plt.close(conv_fig)

    st.subheader("Adım Adım Gezi Sırası ve Segment Detayları")
    steps = []
    cumulative_km = 0.0
    for step_no in range(len(best_tour) - 1):
        u = best_tour[step_no]
        v = best_tour[step_no + 1]
        seg_km = dist_matrix[u, v]
        seg_min = dur_matrix[u, v]
        cumulative_km += seg_km
        steps.append(
            {
                "Adım": step_no + 1,
                "Çıkış": locations[u]["name"],
                "Varış": locations[v]["name"],
                "Sürüş Mesafesi (km)": round(seg_km, 2),
                "Tahmini Süre (dk)": round(seg_min, 1),
                "Kümülatif Mesafe (km)": round(cumulative_km, 2),
            }
        )

    st.dataframe(pd.DataFrame(steps), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
