from __future__ import annotations

import numpy as np
import plotly.graph_objects as go

from .models import FoundationInput


def pressure_grid(data: FoundationInput, n: int = 41):
    x = np.linspace(-data.B_m / 2.0, data.B_m / 2.0, n)
    y = np.linspace(-data.L_m / 2.0, data.L_m / 2.0, n)
    xx, yy = np.meshgrid(x, y)

    q0 = data.vertical_design_load_kN / data.area_m2
    q = (
        q0
        + 12.0 * data.MyEd_kNm * xx / (data.L_m * data.B_m**3)
        + 12.0 * data.MxEd_kNm * yy / (data.B_m * data.L_m**3)
    )

    return x, y, q


def make_pressure_heatmap(data: FoundationInput):
    x, y, q = pressure_grid(data)

    fig = go.Figure(
        data=go.Heatmap(
            z=q,
            x=x,
            y=y,
            colorbar=dict(title="kPa"),
            hovertemplate="x=%{x:.2f} m<br>y=%{y:.2f} m<br>q=%{z:.1f} kPa<extra></extra>",
        )
    )

    fig.add_shape(
        type="rect",
        x0=-data.column_b_m / 2.0,
        x1=data.column_b_m / 2.0,
        y0=-data.column_l_m / 2.0,
        y1=data.column_l_m / 2.0,
        line=dict(width=3),
    )

    fig.update_layout(
        title="Carte de pression sous semelle",
        xaxis_title="Largeur B — axe X (m)",
        yaxis_title="Longueur L — axe Y (m)",
        height=520,
        margin=dict(l=20, r=20, t=60, b=20),
    )

    return fig


def make_pressure_profiles(data: FoundationInput):
    x, y, q = pressure_grid(data)
    mid = len(x) // 2

    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=x,
            y=q[mid, :],
            mode="lines+markers",
            name="Profil selon X au centre Y",
            hovertemplate="x=%{x:.2f} m<br>q=%{y:.1f} kPa<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=y,
            y=q[:, mid],
            mode="lines+markers",
            name="Profil selon Y au centre X",
            hovertemplate="y=%{x:.2f} m<br>q=%{y:.1f} kPa<extra></extra>",
        )
    )

    fig.update_layout(
        title="Profils de pression",
        xaxis_title="Position (m)",
        yaxis_title="Pression q (kPa)",
        height=420,
        margin=dict(l=20, r=20, t=60, b=20),
    )

    return fig
