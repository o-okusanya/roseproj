import logging
import os
logger = logging.getLogger(__name__)

import plotly.express as px
from scripts.Initial import Initializer, hgt_labels, dir_labels, spd_labels, current_spd_labels
from cfg.apiconfig import getStationNames

# Color palettes
hgt_colors     = dict(zip(hgt_labels, ["#E0F7FA", "#4DD0E1", "#0097A7", "#006064", "#002F35"]))
spd_colors     = dict(zip(spd_labels, ["#AED6F1", "#2E86C1", "#1A5276", "#E67E22", "#C0392B"]))
current_colors = dict(zip(current_spd_labels, ["#E8F8F5", "#A3E4D7", "#48C9B0", "#16A085", "#117864"]))

station_names = getStationNames()


class PlotIndividual(Initializer):

    def buildWindFig(self, wind_grouped, sd=None, ed=None, wind_stats=None, timestamp=None):
        """Build individual wind rose figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if wind_stats:
            n_days, n_actual, n_expected, n_pct = wind_stats
            subtitle = (
                f"<b>{full_name} ({self.station}) — {n_days} Day Wind Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]} | Operational: {n_pct}%</sup>"
            )
        else:
            subtitle = (
                f"<b>{full_name} ({self.station}) Wind Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup>"
            )

        if timestamp:
            subtitle += f"<br><sup>Updated: {timestamp}</sup>"

        fig = px.bar_polar(
            wind_grouped,
            r="count",
            theta="dir_bin",
            color="spd_bin",
            hover_data={"pct": ":.1f%%", "count": True},
            color_discrete_map=spd_colors,
            category_orders={"dir_bin": dir_labels, "spd_bin": spd_labels},
            labels={
                "spd_bin": "Wind Speed (kt)",
                "count":   "Observations",
                "pct":     "Frequency (%)",
                "dir_bin": "Direction"
            }
        )

        fig.update_polars(
            angularaxis=dict(direction="clockwise", rotation=90),
            radialaxis=dict(showticklabels=False, ticks=""))
        fig.update_layout(
            title=dict(text=subtitle, x=0.5, xanchor="center", y=0.98, yanchor="top"),
            template="plotly_white",
            width=1200, height=700,
            margin=dict(t=160),
        )
        for ann in fig.layout.annotations:
            ann.update(font=dict(size=13))

        return fig

    def buildWaveFig(self, wave_grouped, sd=None, ed=None, wave_stats=None, timestamp=None):
        """Build individual wave rose figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if wave_stats:
            w_days, w_actual, w_expected, w_pct = wave_stats
            subtitle = (
                f"<b>{full_name} ({self.station}) — {w_days} Day Wave Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]} | Operational: {w_pct}%</sup>"
            )
        else:
            subtitle = (
                f"<b>{full_name} ({self.station}) Wave Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup>"
            )

        if timestamp:
            subtitle += f"<br><sup>Updated: {timestamp}</sup>"

        fig = px.bar_polar(
            wave_grouped,
            r="count",
            theta="dir_bin",
            color="hgt_bin",
            hover_data={"pct": ":.1f%%", "count": True},
            color_discrete_map=hgt_colors,
            category_orders={"dir_bin": dir_labels, "hgt_bin": hgt_labels},
            labels={
                "hgt_bin": "Wave Height (m)",
                "count":   "Observations",
                "pct":     "Frequency (%)",
                "dir_bin": "Direction"
            }
        )

        fig.update_polars(
            angularaxis=dict(direction="clockwise", rotation=90),
            radialaxis=dict(showticklabels=False, ticks=""))
        fig.update_layout(
            title=dict(text=subtitle, x=0.5, xanchor="center", y=0.98, yanchor="top"),
            template="plotly_white",
            width=1200, height=700,
            margin=dict(t=160),
        )
        for ann in fig.layout.annotations:
            ann.update(font=dict(size=13))

        return fig

    def buildCurrentsFig(self, curr_grouped, sd=None, ed=None, curr_stats=None, timestamp=None):
        """Build individual currents rose figure."""
        title_sd  = sd if sd else self.sd
        title_ed  = ed if ed else self.ed
        full_name = station_names.get(self.station, self.station)

        if curr_stats:
            c_days, c_actual, c_expected, c_pct = curr_stats
            subtitle = (
                f"<b>{full_name} ({self.station}) — {c_days} Day Currents Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]} | Operational: {c_pct}%</sup>"
            )
        else:
            subtitle = (
                f"<b>{full_name} ({self.station}) Currents Rose</b><br>"
                f"<sup>{title_sd[:10]} to {title_ed[:10]}</sup>"
            )

        if timestamp:
            subtitle += f"<br><sup>Updated: {timestamp}</sup>"

        fig = px.bar_polar(
            curr_grouped,
            r="count",
            theta="dir_bin",
            color="spd_bin",
            hover_data={"pct": ":.1f%&", "count": True},
            color_discrete_map=current_colors,
            category_orders={"dir_bin": dir_labels, "spd_bin": current_spd_labels},
            labels={
                "spd_bin": "Current Speed (kt)",
                "count":   "Observations",
                "pct":     "Frequency (%)",
                "dir_bin": "Direction"
            }
        )

        fig.update_polars(
            angularaxis=dict(direction="clockwise", rotation=90),
            radialaxis=dict(showticklabels=False, ticks=""))
        fig.update_layout(
            title=dict(text=subtitle, x=0.5, xanchor="center", y=0.97, yanchor="top"),
            template="plotly_white",
            width=1200, height=700,
            margin=dict(t=160),
        )
        for ann in fig.layout.annotations:
            ann.update(font=dict(size=13))

        return fig

    def save(self, fig, fname, output_dir):
        os.makedirs(output_dir, exist_ok=True)
        
        fig.write_html(os.path.join(output_dir, f"{fname}.html"))

        # 2. Wrap the PNG/SVG export in try...except so server missing libraries won't stop the pipeline
        try:
            fig.write_image(os.path.join(output_dir, f"{fname}.png"), scale=2)
            fig.write_image(os.path.join(output_dir, f"{fname}.svg"), scale=2)
        except Exception as e:
            logger.error(f"Failed to export static image ({fname}) due to system/rendering error: {e}")

    def plotWind(self, wind_grouped, fname, sd=None, ed=None,
                 wind_stats=None, output_dir=None, timestamp=None):
        fig = self.buildWindFig(wind_grouped, sd=sd, ed=ed,
                                wind_stats=wind_stats, timestamp=timestamp)
        self.save(fig, fname, output_dir)
        return fig

    def plotWave(self, wave_grouped, fname, sd=None, ed=None,
                 wave_stats=None, output_dir=None, timestamp=None):
        fig = self.buildWaveFig(wave_grouped, sd=sd, ed=ed,
                                wave_stats=wave_stats, timestamp=timestamp)
        self.save(fig, fname, output_dir)
        return fig

    def plotCurrents(self, curr_grouped, fname, sd=None, ed=None,
                     curr_stats=None, output_dir=None, timestamp=None):
        fig = self.buildCurrentsFig(curr_grouped, sd=sd, ed=ed,
                                    curr_stats=curr_stats, timestamp=timestamp)
        self.save(fig, fname, output_dir)
        return fig