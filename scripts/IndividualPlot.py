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

class PlotIndividual(Initializer):

    def buildWindFig(self, wind_grouped, sd=None, ed=None, wind_stats=None):
        """Build individual wind rose figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if wind_stats:
            n_days, n_actual, n_expected, n_pct = wind_stats
            subtitle = f"{n_days} days | {n_actual:,} of {n_expected:,} measurements ({n_pct}% operational)"
        else:
            subtitle = f"{title_sd[:10]} to {title_ed[:10]}"

        fig = px.bar_polar(
            wind_grouped,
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
            },
            template="plotly_white"
        )

        fig.update_layout(
            polar=dict(
                angularaxis=dict(direction="clockwise", rotation=90),
                domain=dict(x=[0.0, 0.55], y=[0.1, 0.9])
            ),
            legend=dict(x=0.58, y=0.9, xanchor="left", yanchor="top"),
            legend_title_text="Wind Speed (kt)",
            title=dict(
                text=(
                    f"Wind Rose — CBIBS {full_name}<br>"
                    f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup><br>"
                    f"<sup>{subtitle}</sup>"
                ),
                x=0.5,
                xanchor="center",
                font_size=16,
            ),
            width=1100,
            height=700,
            margin=dict(t=160),
            annotations=[
                dict(
                    x=0.58, y=0.45,
                    xref="paper", yref="paper",
                    xanchor="left", yanchor="middle",
                    align="left", showarrow=False,
                    text=(
                        "<b>How to Read the Wind Rose</b><br><br>"
                        "<b>Direction:</b> Each spoke points in the<br>"
                        "direction the wind is coming FROM.<br>"
                        "North (top) means wind blowing southward.<br><br>"
                        "<b>Length:</b> The longer the spoke, the more<br>"
                        "frequently wind came from that direction.<br><br>"
                        "<b>Color:</b> Each color band represents a wind<br>"
                        "speed range (kt). Lighter blue = calm winds,<br>"
                        "dark navy = strong winds, orange/red = highest."
                    ),
                    font=dict(size=11),
                )
            ]
        )
        return fig

    def buildWaveFig(self, wave_grouped, sd=None, ed=None, wave_stats=None):
        """Build individual wave rose figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if wave_stats:
            w_days, w_actual, w_expected, w_pct = wave_stats
            subtitle = f"{w_days} days | {w_actual:,} of {w_expected:,} measurements ({w_pct}% operational)"
        else:
            subtitle = f"{title_sd[:10]} to {title_ed[:10]}"

        fig = px.bar_polar(
            wave_grouped,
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
            },
            template="plotly_white"
        )

        fig.update_layout(
            polar=dict(
                angularaxis=dict(direction="clockwise", rotation=90),
                domain=dict(x=[0.0, 0.55], y=[0.1, 0.9])
            ),
            legend=dict(x=0.58, y=0.9, xanchor="left", yanchor="top"),
            legend_title_text="Wave Height (m)",
            title=dict(
                text=(
                    f"Wave Rose — CBIBS {full_name}<br>"
                    f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup><br>"
                    f"<sup>{subtitle}</sup>"
                ),
                x=0.5,
                xanchor="center",
                font_size=16,
            ),
            width=1100,
            height=700,
            margin=dict(t=160),
            annotations=[
                dict(
                    x=0.58, y=0.45,
                    xref="paper", yref="paper",
                    xanchor="left", yanchor="middle",
                    align="left", showarrow=False,
                    text=(
                        "<b>How to Read the Wave Rose</b><br><br>"
                        "<b>Direction:</b> Each spoke points in the<br>"
                        "direction waves are coming FROM,<br>"
                        "oriented clockwise.<br><br>"
                        "<b>Length:</b> The longer the spoke, the more<br>"
                        "frequently waves arrived from that direction.<br><br>"
                        "<b>Color:</b> Each color band represents a wave<br>"
                        "height range (m). Light cyan = small waves,<br>"
                        "dark navy = largest wave heights."
                    ),
                    font=dict(size=11),
                )
            ]
        )
        return fig

    def buildFig(self, wave_grouped, wind_grouped, sd=None, ed=None,
                 wave_stats=None, wind_stats=None):
        """Build combined wave + wind side by side figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if wave_stats and wind_stats:
            w_days, w_actual, w_expected, w_pct = wave_stats
            n_days, n_actual, n_expected, n_pct = wind_stats
            subtitle = (
                f"{w_days} days  |  "
                f"Wave: {w_actual:,} of {w_expected:,} ({w_pct}%)  |  "
                f"Wind: {n_actual:,} of {n_expected:,} ({n_pct}%)"
            )
        else:
            subtitle = f"{title_sd[:10]} to {title_ed[:10]}"

        fig = make_subplots(
            rows=1, cols=2,
            specs=[[{"type": "polar"}, {"type": "polar"}]],
            subplot_titles=[
                f"{full_name} — Wave Rose",
                f"{full_name} — Wind Rose"
            ],
            horizontal_spacing=0.08,
        )

        sub_wave = px.bar_polar(
            wave_grouped,
            r="count", theta="dir_bin", color="hgt_bin",
            hover_data={"pct": ":.1f", "count": False},
            category_orders={"dir_bin": dir_labels, "hgt_bin": hgt_labels},
            color_discrete_map=hgt_colors,
            labels={"hgt_bin": "Wave Height (m)", "dir_bin": "Direction", "pct": "Frequency (%)"}
        )
        seen_wave = set()
        for tr in sub_wave.data:
            tr.showlegend       = tr.name not in seen_wave
            tr.legendgroup      = f"wave_{tr.name}"
            tr.legendgrouptitle = {"text": "Wave Height (m)"} if not seen_wave else {"text": ""}
            seen_wave.add(tr.name)
            fig.add_trace(tr, row=1, col=1)

        sub_wind = px.bar_polar(
            wind_grouped,
            r="count", theta="dir_bin", color="spd_bin",
            hover_data={"pct": ":.1f", "count": False},
            category_orders={"dir_bin": dir_labels, "spd_bin": spd_labels},
            color_discrete_map=spd_colors,
            labels={"spd_bin": "Wind Speed (kt)", "dir_bin": "Direction", "pct": "Frequency (%)"}
        )
        seen_wind = set()
        for tr in sub_wind.data:
            tr.showlegend       = tr.name not in seen_wind
            tr.legendgroup      = f"wind_{tr.name}"
            tr.legendgrouptitle = {"text": "Wind Speed (kt)"} if not seen_wind else {"text": ""}
            seen_wind.add(tr.name)
            fig.add_trace(tr, row=1, col=2)

        fig.update_polars(angularaxis=dict(direction="clockwise", rotation=90))

        fig.update_layout(
            title=dict(
                text=(
                    f"CBIBS Station {full_name}<br>"
                    f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup><br>"
                    f"<sup>{subtitle}</sup>"
                ),
                x=0.5, xanchor="center", font_size=16,
            ),
            template="plotly_white",
            width=1200, height=700,
            margin=dict(t=160),
        )

        for ann in fig.layout.annotations:
            ann.update(font=dict(size=13))

        return fig

    def save(self, fig, fname, output_dir):
        os.makedirs(output_dir, exist_ok=True)
        fig.write_html(os.path.join(output_dir,  f"{fname}.html"))
        fig.write_image(os.path.join(output_dir, f"{fname}.png"), scale=2)
        fig.write_image(os.path.join(output_dir, f"{fname}.svg"), scale=2)
        fig.show()

    def plotWind(self, wind_grouped, fname, sd=None, ed=None,
                 wind_stats=None, output_dir=None):
        fig = self.buildWindFig(wind_grouped, sd=sd, ed=ed, wind_stats=wind_stats)
        self.save(fig, fname, output_dir)
        return fig

    def plotWave(self, wave_grouped, fname, sd=None, ed=None,
                 wave_stats=None, output_dir=None):
        fig = self.buildWaveFig(wave_grouped, sd=sd, ed=ed, wave_stats=wave_stats)
        self.save(fig, fname, output_dir)
        return fig

    def plot(self, wave_grouped, wind_grouped, fname,
             sd=None, ed=None, wave_stats=None, wind_stats=None,
             output_dir=None):
        fig = self.buildFig(
            wave_grouped, wind_grouped,
            sd=sd, ed=ed,
            wave_stats=wave_stats, wind_stats=wind_stats
        )
        self.save(fig, fname, output_dir)
        return fig