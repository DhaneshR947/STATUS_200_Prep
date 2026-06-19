"""Pack-driven theming + small UI helpers for a polished Streamlit look."""
from __future__ import annotations

import streamlit as st

DEFAULT_COLORS = {
    "primary": "#2563EB",
    "accent": "#F59E0B",
    "bg": "#0F172A",
    "surface": "#1E293B",
    "text": "#F8FAFC",
}

SEVERITY_COLORS = {
    "low": "#10B981",
    "medium": "#F59E0B",
    "high": "#F97316",
    "critical": "#EF4444",
}
SEVERITY_FALLBACK = "#64748B"


def colors(pack: dict | None) -> dict:
    c = dict(DEFAULT_COLORS)
    if pack and isinstance(pack.get("colors"), dict):
        c.update({k: v for k, v in pack["colors"].items() if v})
    return c


def severity_color(severity: str | None) -> str:
    return SEVERITY_COLORS.get((severity or "").lower(), SEVERITY_FALLBACK)


def apply_theme(pack: dict | None) -> None:
    c = colors(pack)
    st.markdown(
        f"""
        <style>
        :root {{
            --primary: {c['primary']};
            --accent: {c['accent']};
            --surface: {c['surface']};
        }}
        .stApp {{
            background: linear-gradient(160deg, {c['bg']} 0%, #060a13 100%);
        }}
        section[data-testid="stSidebar"] {{
            background: {c['surface']};
        }}
        h1, h2, h3 {{ color: {c['text']}; }}
        .stButton > button, .stFormSubmitButton > button {{
            background: {c['primary']};
            color: white;
            border: 0;
            border-radius: 10px;
            padding: 0.5rem 1.1rem;
            font-weight: 600;
        }}
        .stButton > button:hover, .stFormSubmitButton > button:hover {{
            filter: brightness(1.1);
        }}
        .s200-kpi {{
            background: {c['surface']};
            border: 1px solid rgba(255,255,255,0.06);
            border-left: 4px solid {c['primary']};
            border-radius: 14px;
            padding: 16px 18px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.25);
        }}
        .s200-kpi .label {{ font-size: 0.8rem; color: #94A3B8; text-transform: uppercase; letter-spacing: .04em; }}
        .s200-kpi .value {{ font-size: 1.9rem; font-weight: 800; color: {c['text']}; line-height: 1.1; }}
        .s200-kpi .help {{ font-size: 0.72rem; color: #64748B; }}
        .s200-badge {{
            display:inline-block; padding: 2px 12px; border-radius: 999px;
            color: white; font-weight: 700; font-size: 0.78rem;
        }}
        .s200-hero {{
            background: linear-gradient(120deg, {c['primary']}22, {c['accent']}22);
            border: 1px solid {c['primary']}55;
            border-radius: 18px; padding: 22px 26px; margin-bottom: 8px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def kpi_card(label: str, value, help_text: str = "") -> str:
    help_html = f'<div class="help">{help_text}</div>' if help_text else ""
    return (
        f'<div class="s200-kpi"><div class="label">{label}</div>'
        f'<div class="value">{value}</div>{help_html}</div>'
    )


def render_kpis(kpis: list[dict]) -> None:
    if not kpis:
        return
    cols = st.columns(len(kpis))
    for col, kpi in zip(cols, kpis):
        with col:
            st.markdown(
                kpi_card(kpi.get("label", ""), kpi.get("value", ""), kpi.get("help", "")),
                unsafe_allow_html=True,
            )


def severity_badge(severity: str | None) -> str:
    sev = severity or "n/a"
    return f'<span class="s200-badge" style="background:{severity_color(severity)}">{sev.upper()}</span>'


def hero(icon: str, name: str, tagline: str) -> None:
    st.markdown(
        f'<div class="s200-hero"><h1 style="margin:0">{icon} {name}</h1>'
        f'<p style="margin:.3rem 0 0;color:#CBD5E1;font-size:1.05rem">{tagline}</p></div>',
        unsafe_allow_html=True,
    )
