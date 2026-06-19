from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import theme

_DARK = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font_color="#CBD5E1",
    margin=dict(l=10, r=10, t=40, b=10),
    height=320,
)
_SEV_ORDER = ["low", "medium", "high", "critical"]


def _style(fig: go.Figure) -> go.Figure:
    fig.update_layout(**_DARK)
    return fig


def severity_chart(stats: dict) -> None:
    data = stats.get("by_severity", [])
    if not data:
        st.info("No severity data yet.")
        return
    df = pd.DataFrame(data)
    df["order"] = df["name"].apply(lambda n: _SEV_ORDER.index(n) if n in _SEV_ORDER else 99)
    df = df.sort_values("order")
    fig = px.bar(
        df, x="name", y="value", title="By severity", color="name",
        color_discrete_map={k: theme.severity_color(k) for k in _SEV_ORDER},
    )
    fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="")
    st.plotly_chart(_style(fig), use_container_width=True)


def category_chart(stats: dict, primary: str) -> None:
    data = stats.get("by_category", [])
    if not data:
        st.info("No category data yet.")
        return
    df = pd.DataFrame(data).head(10).sort_values("value")
    fig = px.bar(df, x="value", y="name", orientation="h", title="Top categories")
    fig.update_traces(marker_color=primary)
    fig.update_layout(xaxis_title="", yaxis_title="")
    st.plotly_chart(_style(fig), use_container_width=True)


def status_chart(stats: dict) -> None:
    data = stats.get("by_status", [])
    if not data:
        st.info("No status data yet.")
        return
    df = pd.DataFrame(data)
    fig = px.pie(df, names="name", values="value", title="By status", hole=0.55)
    st.plotly_chart(_style(fig), use_container_width=True)


def timeline_chart(stats: dict, accent: str) -> None:
    data = stats.get("timeline", [])
    if not data:
        st.info("No timeline data yet.")
        return
    df = pd.DataFrame(data)
    fig = px.area(df, x="date", y="count", title="Reports over time (last 14 days)")
    # pack colours are hex, so an 8-digit hex (RRGGBBAA) gives a translucent fill.
    fill = accent + "33" if accent.startswith("#") and len(accent) == 7 else accent
    fig.update_traces(line_color=accent, fillcolor=fill)
    fig.update_layout(xaxis_title="", yaxis_title="")
    st.plotly_chart(_style(fig), use_container_width=True)


def render_charts(stats: dict, pack: dict) -> None:
    colors = theme.colors(pack)
    row1 = st.columns(2)
    with row1[0]:
        severity_chart(stats)
    with row1[1]:
        status_chart(stats)
    timeline_chart(stats, colors["accent"])
    category_chart(stats, colors["primary"])


def render(client, token, pack, user) -> None:
    theme.hero(pack.get("icon", "📊"), f"{pack.get('name', 'STATUS 200')} Dashboard", pack.get("tagline", ""))
    stats = client.dashboard_stats(token)

    theme.render_kpis(stats.get("kpis", []))
    st.write("")

    metrics = (stats.get("pack") or {}).get("metrics") or []
    if metrics:
        st.caption("Key metrics for this theme: " + " · ".join(metrics))

    render_charts(stats, pack)
