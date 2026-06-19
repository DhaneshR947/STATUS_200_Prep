from __future__ import annotations

import pandas as pd
import streamlit as st

import theme
from api_client import APIError
from views.dashboard import render_charts


def render(client, token, pack, user) -> None:
    theme.hero("🛠️", f"{pack.get('name', 'STATUS 200')} · Admin", "Organisation-wide operations view")

    try:
        stats = client.admin_stats(token)
    except APIError as exc:
        st.error(f"Could not load admin stats: {exc}")
        return

    theme.render_kpis(stats.get("kpis", []))
    st.write("")
    render_charts(stats, pack)

    st.divider()
    st.subheader("👥 User management")
    try:
        users = client.list_users(token)
    except APIError as exc:
        st.error(f"Could not load users: {exc}")
        return

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "ID": u["id"],
                    "Name": u.get("full_name") or "—",
                    "Email": u["email"],
                    "Role": u["role"],
                    "Active": "✅" if u.get("is_active") else "🚫",
                    "Joined": (u.get("created_at") or "")[:10],
                }
                for u in users
            ]
        ),
        use_container_width=True,
        hide_index=True,
        height=320,
    )

    with st.expander("✏️ Edit a user"):
        id_to_user = {u["id"]: u for u in users}
        col1, col2, col3, col4 = st.columns([1, 1, 1, 1])
        with col1:
            uid = st.selectbox("User ID", list(id_to_user.keys()))
        selected = id_to_user.get(uid, {})
        with col2:
            roles = ["user", "responder", "admin"]
            role = st.selectbox(
                "Role", roles, index=roles.index(selected.get("role", "user")) if selected.get("role") in roles else 0
            )
        with col3:
            active = st.checkbox("Active", value=bool(selected.get("is_active", True)))
        with col4:
            st.write("")
            st.write("")
            if st.button("Update"):
                try:
                    client.update_user(token, int(uid), {"role": role, "is_active": active})
                    st.success(f"Updated user #{uid}.")
                    st.rerun()
                except APIError as exc:
                    st.error(f"Update failed: {exc}")
