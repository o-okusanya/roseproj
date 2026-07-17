import logging
import os
logger = logging.getLogger(__name__)

import plotly.express as px
from plotly.subplots import make_subplots
from scripts.Initial import Initializer, hgt_labels, dir_labels, spd_labels

hgt_colors = dict(zip(hgt_labels, ["#E0F7FA", "#4DD0E1", "#0097A7", "#006064", "#002F35"]))
spd_colors = dict(zip(spd_labels, ["#AED6F1", "#2E86C1", "#1A5276", "#E67E22", "#C0392B"]))

station_names = {
    "AN": "Annapolis",
    "SR": "Stingray Point",
    "PL": "Point Lookout",
    "BH": "Baltimore Harbor",
    "GR": "Gooses Reef",
    "YS": "York Spit"
}

howtoread = """
<b>How to Read the Roses</b><br><br>
<b>Direction:</b> Each spoke points in the direction wind/waves
are coming FROM, oriented clockwise.<br><br>
<b>Length:</b> The longer the spoke, the more frequently
wind/waves arrived from that direction.<br><br>
<b>Left column:</b> Wave Rose — color = wave height (m)<br>
<b>Right column:</b> Wind Rose — color = wind speed (kt)<br><br>
"""

class GridPlot(Initializer):
    def buildGrid(self, wave_results, wind_results, fname,
                  wave_stats=None, wind_stats=None):
        stations = list(wave_results.keys())
        rows     = len(stations)
        cols     = 2

        titles = []
        for st in stations:
            name = station_names.get(st, st)
            if wave_stats and wind_stats and st in wave_stats and st in wind_stats:
                w_days, w_actual, w_expected, w_pct = wave_stats[st]
                n_days, n_actual, n_expected, n_pct = wind_stats[st]
                wave_sub = f"{w_actual:,} obs ({w_pct}%)"
                wind_sub = f"{n_actual:,} obs ({n_pct}%)"
            else:
                wave_sub = ""
                wind_sub = ""
            titles.append(f"{name} — Wave {wave_sub}")
            titles.append(f"{name} — Wind {wind_sub}")

        fig = make_subplots(
            rows=rows, cols=cols,
            specs=[[{"type": "polar"}] * cols for _ in range(rows)],
            subplot_titles=titles,
            horizontal_spacing=0.08,
            vertical_spacing=0.08,
        )

        seen_wave = set()
        seen_wind = set()

        for i, st in enumerate(stations):
            row = i + 1

            # Wave rose (left)
            if st in wave_results:
                sub_wave = px.bar_polar(
                    wave_results[st],
                    r="count",
                    theta="dir_bin",
                    color="hgt_bin",
                    hover_data={"pct": ":.1f", "count": False},
                    category_orders={"dir_bin": dir_labels, "hgt_bin": hgt_labels},
                    color_discrete_map=hgt_colors,
                    labels={
                        "hgt_bin": "Wave Height (m)",
                        "dir_bin": "Direction",
                        "pct":     "Frequency (%)"
                    }
                )
                for tr in sub_wave.data:
                    tr.showlegend       = tr.name not in seen_wave
                    tr.legendgroup      = f"wave_{tr.name}"
                    tr.legendgrouptitle = {"text": "Wave Height (m)"} if not seen_wave else {"text": ""}
                    seen_wave.add(tr.name)
                    fig.add_trace(tr, row=row, col=1)

            # Wind rose (right)
            if st in wind_results:
                sub_wind = px.bar_polar(
                    wind_results[st],
                    r="count",
                    theta="dir_bin",
                    color="spd_bin",
                    hover_data={"pct": ":.1f", "count": False},
                    category_orders={"dir_bin": dir_labels, "spd_bin": spd_labels},
                    color_discrete_map=spd_colors,
                    labels={
                        "spd_bin": "Wind Speed (kt)",
                        "dir_bin": "Direction",
                        "pct":     "Frequency (%)"
                    }
                )
                for tr in sub_wind.data:
                    tr.showlegend       = tr.name not in seen_wind
                    tr.legendgroup      = f"wind_{tr.name}"
                    tr.legendgrouptitle = {"text": "Wind Speed (kt)"} if not seen_wind else {"text": ""}
                    seen_wind.add(tr.name)
                    fig.add_trace(tr, row=row, col=2)

        fig.update_polars(angularaxis=dict(direction="clockwise", rotation=90))

        for j in range(len(stations) * 2 + 1, rows * cols + 1):
            key = "polar" if j == 1 else f"polar{j}"
            fig.update_layout({key: dict(
                radialaxis=dict(visible=False),
                angularaxis=dict(visible=False)
            )})

        fig.update_layout(
            title=dict(
                text=f"{fname}<br><br><sup>{howtoread}</sup>",
                x=0.5,
                xanchor="center",
                y=0.98,
                yanchor="top",
            ),
            margin=dict(t=380),
            template="plotly_white",
            width=1100,
            height=420 * rows,
        )

        for ann in fig.layout.annotations:
            ann.update(y=ann.y + 0.03, yanchor="bottom", font=dict(size=13))

        return fig

    def save(self, fig, fname, output_dir=None):
        if output_dir is None:
            output_dir = r"C:\Users\ncbof\hypoxia\roseproj\dataOutput"
        os.makedirs(output_dir, exist_ok=True)
        fig.write_html(os.path.join(output_dir,  f"{fname}.html"))
        fig.write_image(os.path.join(output_dir, f"{fname}.png"), scale=2)
        fig.write_image(os.path.join(output_dir, f"{fname}.svg"), scale=2)
        fig.show()