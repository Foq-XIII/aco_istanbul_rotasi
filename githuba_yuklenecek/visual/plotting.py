"""
En kısa rotanın Folium haritası üzerinde çizimi, statik rota grafiği
ve iterasyonlara göre yakınsama grafiği üretimi.
"""

import os
from typing import List, Dict, Optional
import folium
import matplotlib.pyplot as plt


def create_route_map(locations: List[Dict], best_tour: List[int]) -> folium.Map:
    """
    En kısa gezi rotasını gerçek İstanbul haritası üzerinde durak numaraları
    ve yönlü çizgi ile birlikte çizer.
    """
    avg_lat = sum(loc["lat"] for loc in locations) / len(locations)
    avg_lng = sum(loc["lng"] for loc in locations) / len(locations)

    route_map = folium.Map(location=[avg_lat, avg_lng], zoom_start=12, tiles="OpenStreetMap")

    route_coords = [(locations[idx]["lat"], locations[idx]["lng"]) for idx in best_tour]
    folium.PolyLine(
        locations=route_coords,
        color="#d62728",
        weight=4,
        opacity=0.85,
        tooltip="En Kısa ACO Tur Rotası",
    ).add_to(route_map)

    for order, node_idx in enumerate(best_tour[:-1], start=1):
        loc = locations[node_idx]
        is_start = order == 1
        bg_color = "#1f77b4" if is_start else "#d62728"

        popup_html = (
            f"<b>{order}. Durak: {loc['name']}</b><br>"
            f"{'<i>(Başlangıç ve Bitiş Noktası)</i><br>' if is_start else ''}"
            f"<small>{loc['address']}</small>"
        )

        folium.Marker(
            location=[loc["lat"], loc["lng"]],
            popup=folium.Popup(popup_html, max_width=280),
            tooltip=f"{order}. {loc['name']}",
            icon=folium.DivIcon(
                html=(
                    f"<div style='background-color:{bg_color}; color:white; "
                    f"border-radius:50%; width:26px; height:26px; text-align:center; "
                    f"line-height:26px; font-weight:bold; font-size:12px; "
                    f"border:2px solid white; box-shadow:0 1px 4px rgba(0,0,0,0.4);'>"
                    f"{order}</div>"
                )
            ),
        ).add_to(route_map)

    return route_map


def plot_convergence(
    best_history: List[float],
    iter_best_history: List[float],
    save_path: Optional[str] = "figure/convergence.png",
) -> plt.Figure:
    """İterasyonlara göre en kısa mesafe değişimini (yakınsama grafiği) çizer."""
    iterations = list(range(1, len(best_history) + 1))

    fig, ax = plt.subplots(figsize=(9, 4.8))
    ax.plot(
        iterations,
        iter_best_history,
        label="İterasyonun En İyisi (km)",
        color="#aec7e8",
        linewidth=1.5,
        alpha=0.9,
    )
    ax.plot(
        iterations,
        best_history,
        label="Genel En Kısa Mesafe (km)",
        color="#1f77b4",
        linewidth=2.4,
    )

    ax.set_title("ACO Yakınsama Grafiği (İterasyon - Mesafe)")
    ax.set_xlabel("İterasyon Sayısı")
    ax.set_ylabel("Toplam Sürüş Mesafesi (km)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150)

    return fig


def plot_static_route(
    locations: List[Dict],
    best_tour: List[int],
    save_path: Optional[str] = "figure/rota.png",
) -> plt.Figure:
    """Rota koordinatlarının statik PNG grafiğini oluşturur ve figure/ klasörüne kaydeder."""
    fig, ax = plt.subplots(figsize=(9, 6))

    lngs = [locations[idx]["lng"] for idx in best_tour]
    lats = [locations[idx]["lat"] for idx in best_tour]

    ax.plot(lngs, lats, color="#d62728", linewidth=2, zorder=2, label="Optimum Tur")
    ax.scatter(lngs[:-1], lats[:-1], color="#1f77b4", s=70, zorder=3)

    for order, idx in enumerate(best_tour[:-1], start=1):
        loc = locations[idx]
        ax.annotate(
            f"{order}. {loc['name']}",
            (loc["lng"], loc["lat"]),
            textcoords="offset points",
            xytext=(5, 5),
            fontsize=8,
        )

    ax.set_title("İstanbul 15 Tarihi Mekan - En Kısa Tur Rotası")
    ax.set_xlabel("Boylam (Longitude)")
    ax.set_ylabel("Enlem (Latitude)")
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.legend()
    fig.tight_layout()

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        fig.savefig(save_path, dpi=150)

    return fig
