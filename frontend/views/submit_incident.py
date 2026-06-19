from __future__ import annotations

import streamlit as st

import theme
from api_client import APIError


def render_analysis_block(data: dict, pack: dict) -> None:
    """Render an AI analysis result (works for incident.analysis or /analyze)."""
    if not data:
        st.info("No analysis available.")
        return
    c1, c2, c3 = st.columns([1, 1, 2])
    with c1:
        st.markdown("**Severity**")
        st.markdown(theme.severity_badge(data.get("severity")), unsafe_allow_html=True)
    with c2:
        st.markdown("**Category**")
        st.markdown(f"### {data.get('category', '—')}")
    with c3:
        conf = float(data.get("confidence", 0) or 0)
        st.markdown("**Confidence**")
        st.progress(min(max(conf, 0.0), 1.0), text=f"{conf*100:.0f}%")

    st.markdown("**AI summary**")
    st.write(data.get("summary", ""))

    actions = data.get("recommended_actions") or []
    if actions:
        st.markdown("**Recommended actions**")
        for a in actions:
            st.markdown(f"- {a}")


def render(client, token, pack, user) -> None:
    theme.hero(pack.get("icon", "📝"), f"Submit to {pack.get('name', 'STATUS 200')}", pack.get("tagline", ""))
    if pack.get("crisis_note"):
        st.warning(pack["crisis_note"])

    categories = pack.get("categories", [])
    with st.form("incident_form"):
        title = st.text_input("Title *", placeholder="Short summary of what happened")
        description = st.text_area("Description *", height=150, placeholder="Describe the situation in detail…")
        col1, col2, col3 = st.columns(3)
        with col1:
            location = st.text_input("Location")
        with col2:
            category = st.selectbox("Category", ["(let AI decide)"] + categories)
        with col3:
            anonymous = st.checkbox("Submit anonymously")
        submitted = st.form_submit_button("Submit & analyze", use_container_width=True)

    if submitted:
        if not title.strip() or not description.strip():
            st.error("Title and description are required.")
        else:
            payload = {
                "title": title.strip(),
                "description": description.strip(),
                "location": location.strip() or None,
                "is_anonymous": anonymous,
            }
            if category and not category.startswith("("):
                payload["category"] = category
            try:
                with st.spinner("Submitting and running AI analysis…"):
                    inc = client.create_incident(token, payload)
                st.success(f"Report #{inc['id']} submitted and analysed.")
                st.divider()
                st.subheader("🤖 AI triage")
                render_analysis_block(inc.get("analysis") or {}, pack)
            except APIError as exc:
                st.error(f"Submission failed: {exc}")

    st.divider()
    with st.expander("⚡ Quick AI analysis (without saving a report)"):
        qt = st.text_input("Title", key="qa_title")
        qd = st.text_area("Description", key="qa_desc", height=90)
        if st.button("Analyze now"):
            if not qt.strip():
                st.error("Enter a title to analyze.")
            else:
                with st.spinner("Analyzing…"):
                    res = client.analyze(token, qt.strip(), qd.strip())
                render_analysis_block(res, pack)
