from __future__ import annotations

import streamlit as st

from api_client import APIError


def render(client, pack) -> None:
    st.subheader("Sign in")
    col1, col2 = st.columns([2, 1])
    with col1:
        with st.form("login_form"):
            email = st.text_input("Email", value="admin@status200.dev")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            try:
                token = client.login(email.strip(), password)
                st.session_state.token = token
                st.session_state.user = client.me(token)
                st.rerun()
            except APIError as exc:
                st.error(f"Login failed: {exc}")
    with col2:
        st.info(
            "**Demo accounts**\n\n"
            "Admin · `admin@status200.dev` / `admin123`\n\n"
            "User · `user1@status200.dev` / `demo12345`"
        )
