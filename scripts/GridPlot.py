import logging
import os
logger = logging.getLogger(__name__)

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from scripts.Initial import Initializer, hgt_labels, dir_labels, spd_labels, current_spd_labels
from cfg.apiconfig import getStationNames

# Color palettes
hgt_colors     = dict(zip(hgt_labels, ["#E0F7FA", "#4DD0E1", "#0097A7", "#006064", "#002F35"]))
spd_colors     = dict(zip(spd_labels, ["#AED6F1", "#2E86C1", "#1A5276", "#E67E22", "#C0392B"]))
current_colors = dict(zip(current_spd_labels, ["#E8F8F5", "#A3E4D7", "#48C9B0", "#16A085", "#117864"]))

GREY_COLOR     = "#CCCCCC"
DARK_GREY      = "#999999"

station_names = getStationNames()

howtoread = """
<b>How to Read the Roses</b><br><br>
<b>Direction:</b> Each spoke points in the direction wind, waves, or currents
are coming FROM, oriented clockwise.<br><br>
<b>Length:</b> Radial axis represents raw observation count.<br><br>
<b>Left column:</b> Wave Rose — color = wave height (m)<br>
<b>Middle column:</b> Wind Rose — color = wind speed (kt)<br>
<b>Right column:</b> Currents Rose — color = current speed (kt)<br><br>
"""

class GridPlot(Initializer):

    def _add_nodata_trace(self, fig, row, col, var_name, show_legend):
        """Adds a flat greyscale placeholder rose when data is missing."""
        dummy_trace = go.Barpolar(
            r=[1] * 8,
            theta=dir_labels,
            marker_color=GREY_COLOR,
            marker_line_color=DARK_GREY,
            marker_line_width=1,
            opacity=0.6,
            name="No Data",
            legendgroup="nodata",
            showlegend=show_legend,
            hoverinfo="text",
            hovertext="No Data Available"
        )
        fig.add_trace(dummy_trace, row=row, col=col)

    def buildGrid(self, wave_results, wind_results, fname, wave_stats=None, wind_stats=None,
                  current_results=None, current_stats=None, timestamp = None):
        stations = list(set(
            list(wave_results.keys()) +
            list(wind_results.keys()) +
            list((current_results or {}).keys())
        ))
        stations.sort()

        cols = 3 if current_results is not None else 2
        rows = len(stations)

        specs      = [[{"type": "polar"} for _ in range(cols)] for _ in range(rows)]
        sub_titles = []

        for st in stations:
            st_name = station_names.get(st, st)

            # Wave Subtitle
            if st in wave_results and not wave_results[st].empty:
                w_str = f"{st_name} ({st}) Wave"
                if wave_stats and st in wave_stats:
                    _, w_act, w_exp, w_pct = wave_stats[st]
                    w_str += f"<br><sup>Oper: {w_pct}%</sup>"
            else:
                w_str = f"{st_name} ({st}) Wave<br><sup>No Data</sup>"
            sub_titles.append(w_str)

            # Wind Subtitle
            if st in wind_results and not wind_results[st].empty:
                n_str = f"{st_name} ({st}) Wind"
                if wind_stats and st in wind_stats:
                    _, n_act, n_exp, n_pct = wind_stats[st]
                    n_str += f"<br><sup>Oper: {n_pct}%</sup>"
            else:
                n_str = f"{st_name} ({st}) Wind<br><sup>No Data</sup>"
            sub_titles.append(n_str)

            # Currents Subtitle (if currents column enabled)
            if cols == 3:
                if current_results and st in current_results and not current_results[st].empty:
                    c_str = f"{st_name} ({st}) Currents"
                    if current_stats and st in current_stats:
                        _, c_act, c_exp, c_pct = current_stats[st]
                        c_str += f"<br><sup>Oper: {c_pct}%</sup>"
                else:
                    c_str = f"{st_name} ({st}) Currents<br><sup>No Data</sup>"
                sub_titles.append(c_str)

        fig = make_subplots(
            rows=rows, cols=cols,
            specs=specs,
            subplot_titles=sub_titles,
            vertical_spacing=0.08,
            horizontal_spacing=0.05
        )

        seen_wave, seen_wind, seen_curr = set(), set(), set()
        seen_nodata = False

        for i, st in enumerate(stations):
            row = i + 1

            # Wave Column
            if st in wave_results and not wave_results[st].empty:
                w_fig = px.bar_polar(
                    wave_results[st], r="count", theta="dir_bin", color="hgt_bin",
                    hover_data={"pct": ":.1f%", "count": True},
                    color_discrete_map=hgt_colors,
                    category_orders={"dir_bin": dir_labels, "spd_bin": hgt_labels},
                    labels={"spd_bin": "Wave Height (m)", "count": "Observations", "pct": "Frequency (%)"}
                )
                for tr in w_fig.data:
                    tr.legendgroup = f"wave_{tr.name}"
                    tr.showlegend  = tr.name not in seen_wave
                    tr.legendgrouptitle = {"text": "Wave Height (m)"} if not seen_wave else {"text": ""}
                    seen_wave.add(tr.name)
                    fig.add_trace(tr, row=row, col=1)
            else:
                self._add_nodata_trace(fig, row, 1, "Wave", show_legend=not seen_nodata)
                seen_nodata = True

            # Wind Column
            if st in wind_results and not wind_results[st].empty:
                n_fig = px.bar_polar(
                    wind_results[st], r="count", theta="dir_bin", color="spd_bin",
                    hover_data={"pct": ":.1f%", "count": True},
                    color_discrete_map=spd_colors,
                    category_orders={"dir_bin": dir_labels, "spd_bin": spd_labels},
                    labels={"spd_bin": "Wind Speed (kt)", "count": "Observations", "pct": "Frequency (%)"}
                )
                for tr in n_fig.data:
                    tr.legendgroup = f"wind_{tr.name}"
                    tr.showlegend  = tr.name not in seen_wind
                    tr.legendgrouptitle = {"text": "Wind Speed (kt)"} if not seen_wind else {"text": ""}
                    seen_wind.add(tr.name)
                    fig.add_trace(tr, row=row, col=2)
            else:
                self._add_nodata_trace(fig, row, 2, "Wind", show_legend=not seen_nodata)
                seen_nodata = True

            # Currents Column (if active)
            if cols == 3:
                if current_results and st in current_results and not current_results[st].empty:
                    c_fig = px.bar_polar(
                        current_results[st], r="count", theta="dir_bin", color="spd_bin",
                        hover_data={"pct": ":.1f%%", "count": True},
                        color_discrete_map=current_colors,
                        category_orders={"dir_bin": dir_labels, "spd_bin": current_spd_labels},
                        labels={"spd_bin": "Current Speed (kt)", "count": "Observations", "pct": "Frequency (%)"}
                    )
                    for tr in c_fig.data:
                        tr.legendgroup = f"curr_{tr.name}"
                        tr.showlegend  = tr.name not in seen_curr
                        tr.legendgrouptitle = {"text": "Current Speed (kt)"} if not seen_curr else {"text": ""}
                        seen_curr.add(tr.name)
                        fig.add_trace(tr, row=row, col=3)
                else:
                    self._add_nodata_trace(fig, row, 3, "Currents", show_legend=not seen_nodata)
                    seen_nodata = True

        fig.update_polars(
            angularaxis=dict(direction="clockwise", rotation=90),
            radialaxis=dict(showticklabels=False, ticks=""))

        fig.update_layout(
            title=dict(
                text=f"{fname}<br><br><sup>{howtoread}</sup>"
                     + (f"<br><sup>Updated: {timestamp}</sup>" if timestamp else ""),
                x=0.5, xanchor="center", y=0.98, yanchor="top",
            ),
            margin=dict(t=380),
            template="plotly_white",
            width=550 * cols,
            height=420 * rows,
        )

        for ann in fig.layout.annotations:
            ann.update(y=ann.y + 0.03, yanchor="bottom", font=dict(size=13))

        return fig

    def save(self, fig, fname, output_dir=None):
        if output_dir is None:
            output_dir = "."
        os.makedirs(output_dir, exist_ok=True)

        fig.write_html(os.path.join(output_dir, f"{fname}.html"))

        # 2. Wrap the PNG/SVG export in try...except so server missing libraries won't stop the pipeline
        try:
            fig.write_image(os.path.join(output_dir, f"{fname}.png"), scale=2)
            fig.write_image(os.path.join(output_dir, f"{fname}.svg"), scale=2)
        except Exception as e:
            logger.error(f"Failed to export static image ({fname}) due to system/rendering error: {e}")