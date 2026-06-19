from __future__ import annotations

import streamlit as st

from api_client import APIError


def render(client, pack) -> None:
    st.subheader("Create an account")
    with st.form("register_form"):
        full_name = st.text_input("Full name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password", help="At least 6 characters")
        submitted = st.form_submit_button("Register", use_container_width=True)
    if submitted:
        if not email or len(password) < 6:
            st.error("A valid email and a password of at least 6 characters are required.")
            return
        try:
            client.register(email.strip(), password, full_name.strip())
            token = client.login(email.strip(), password)
            st.session_state.token = token
            st.session_state.user = client.me(token)
            st.success("Account created — welcome!")
            st.rerun()
        except APIError as exc:
            st.error(f"Registration failed: {exc}")
