import os
import logging
logger = logging.getLogger(__name__)

import numpy as np
import plotly.graph_objects as go

class NoDataPlot:
    """
    Generates a greyscale placeholder wind/wave rose when
    a sensor has insufficient data (< 12 hours).
    The message dynamically names the station and time range.
    """

    GREY       = "#CCCCCC"
    DARK_GREY  = "#888888"
    TEXT_COLOR = "#444444"

    DIR_LABELS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]

    @staticmethod
    def build(station_name, var_type, sd, ed, message=None):
        """
        Build a greyscale placeholder rose.

        station_name : full name e.g. 'Annapolis'
        var_type     : 'wind', 'wave', or 'currents'
        sd           : start date string
        ed           : end date string
        message      : override default message if needed
        """
        if message is None:
            message = (
                f"No {var_type.title()} data for {station_name} available<br>"
                f"<sup>{sd[:10]} to {ed[:10]}</sup>"
            )

        # Build a flat dummy rose — equal counts in all directions
        dummy_r      = [1] * 8
        dummy_theta  = NoDataPlot.DIR_LABELS

        fig = go.Figure()

        fig.add_trace(go.Barpolar(
            r     = dummy_r,
            theta = dummy_theta,
            marker_color     = NoDataPlot.GREY,
            marker_line_color= NoDataPlot.DARK_GREY,
            marker_line_width= 1,
            opacity          = 0.4,
            showlegend       = False,
            hoverinfo        = "none",
        ))

        fig.update_layout(
            polar=dict(
                angularaxis=dict(
                    direction  = "clockwise",
                    rotation   = 90,
                    tickfont   = dict(color=NoDataPlot.DARK_GREY),
                    gridcolor  = NoDataPlot.DARK_GREY,
                    linecolor  = NoDataPlot.DARK_GREY,
                ),
                radialaxis=dict(
                    visible   = False,
                    gridcolor = NoDataPlot.GREY,
                ),
                bgcolor = "#F5F5F5",
            ),
            title=dict(
                text      = message,
                x         = 0.5,
                xanchor   = "center",
                font      = dict(size=16, color=NoDataPlot.TEXT_COLOR),
            ),
            paper_bgcolor = "#F0F0F0",
            plot_bgcolor  = "#F0F0F0",
            width  = 700,
            height = 700,
            annotations=[
                dict(
                    text      = "NO DATA AVAILABLE",
                    x         = 0.5,
                    y         = 0.5,
                    xref      = "paper",
                    yref      = "paper",
                    xanchor   = "center",
                    yanchor   = "middle",
                    font      = dict(
                        size  = 28,
                        color = "rgba(100,100,100,0.35)",
                        family= "Arial Black"
                    ),
                    showarrow = False,
                    textangle = -30,
                )
            ]
        )

        return fig

    @staticmethod
    def save(fig, path):
        """Save the placeholder to HTML and SVG."""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        base = os.path.splitext(path)[0]
        fig.write_html(f"{base}.html")
        fig.write_image(f"{base}.svg", scale=2)
        logger.info(f"Saved no-data placeholder: {base}")

    @staticmethod
    def buildAndSave(station_name, var_type, sd, ed, path, message=None):
        """Convenience — build and save in one call."""
        fig = NoDataPlot.build(station_name, var_type, sd, ed, message)
        NoDataPlot.save(fig, path)