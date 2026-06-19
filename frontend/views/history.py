from __future__ import annotations

import pandas as pd
import streamlit as st

import theme
from api_client import APIError
from views.submit_incident import render_analysis_block

_STATUSES = ["open", "triaged", "in_progress", "resolved", "closed"]


def render(client, token, pack, user) -> None:
    st.header("🗂️ Incident history")
    categories = pack.get("categories", [])
    severities = pack.get("severity_levels", ["low", "medium", "high", "critical"])

    c1, c2, c3 = st.columns(3)
    status_f = c1.selectbox("Status", ["All", *_STATUSES])
    sev_f = c2.selectbox("Severity", ["All", *severities])
    cat_f = c3.selectbox("Category", ["All", *categories])

    filters = {}
    if status_f != "All":
        filters["status"] = status_f
    if sev_f != "All":
        filters["severity"] = sev_f
    if cat_f != "All":
        filters["category"] = cat_f

    try:
        incidents = client.list_incidents(token, **filters)
    except APIError as exc:
        st.error(f"Could not load incidents: {exc}")
        return

    if not incidents:
        st.info("No incidents match these filters yet.")
        return

    df = pd.DataFrame(
        [
            {
                "ID": i["id"],
                "Title": i["title"],
                "Category": i.get("category") or "—",
                "Severity": (i.get("severity") or "—"),
                "Status": i.get("status"),
                "Created": (i.get("created_at") or "")[:10],
            }
            for i in incidents
        ]
    )
    st.caption(f"{len(incidents)} report(s)")
    st.dataframe(df, use_container_width=True, hide_index=True)

    st.subheader("Details")
    can_update = user.get("role") in ("admin", "responder")
    for inc in incidents[:50]:
        sev = inc.get("severity")
        with st.expander(f"#{inc['id']} · {inc['title']}  —  {(sev or 'n/a').upper()}"):
            st.markdown(theme.severity_badge(sev), unsafe_allow_html=True)
            st.write(inc.get("description") or "")
            meta = []
            if inc.get("location"):
                meta.append(f"📍 {inc['location']}")
            if inc.get("status"):
                meta.append(f"Status: **{inc['status']}**")
            if inc.get("created_at"):
                meta.append(f"🕒 {inc['created_at'][:16].replace('T',' ')}")
            st.caption(" · ".join(meta))

            if inc.get("analysis"):
                st.markdown("---")
                render_analysis_block(inc["analysis"], pack)

            if can_update:
                st.markdown("---")
                cols = st.columns([2, 1])
                with cols[0]:
                    new_status = st.selectbox(
                        "Update status",
                        _STATUSES,
                        index=_STATUSES.index(inc["status"]) if inc.get("status") in _STATUSES else 0,
                        key=f"status_{inc['id']}",
                    )
                with cols[1]:
                    st.write("")
                    st.write("")
                    if st.button("Save", key=f"save_{inc['id']}"):
                        try:
                            client.update_incident(token, inc["id"], {"status": new_status})
                            st.success("Status updated.")
                            st.rerun()
                        except APIError as exc:
                            st.error(f"Update failed: {exc}")
