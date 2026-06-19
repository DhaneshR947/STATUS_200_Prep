"""STATUS 200 — Streamlit frontend entrypoint, routing and auth gate."""
from __future__ import annotations

import streamlit as st

import theme
from api_client import APIClient, APIError
from views import (
    admin,
    assistant,
    dashboard,
    documents,
    history,
    login,
    register,
    submit_incident,
)

st.set_page_config(page_title="STATUS 200", page_icon="🛡️", layout="wide")


@st.cache_data(ttl=120, show_spinner=False)
def load_pack(base_url: str) -> dict:
    try:
        return APIClient(base_url).get_pack()
    except Exception:
        return {}


@st.cache_data(ttl=120, show_spinner=False)
def load_provider(base_url: str) -> dict:
    try:
        return APIClient(base_url).provider()
    except Exception:
        return {}


def ensure_state() -> None:
    st.session_state.setdefault("token", None)
    st.session_state.setdefault("user", None)


def logout() -> None:
    st.session_state.token = None
    st.session_state.user = None
    for k in ("assistant_convo", "doc_chat"):
        st.session_state.pop(k, None)


def sidebar_brand(pack: dict) -> None:
    icon = pack.get("icon", "🛡️")
    name = pack.get("name", "STATUS 200")
    st.markdown(f"## {icon} {name}")
    st.caption(pack.get("tagline", "Social-impact platform"))


def provider_badge(client: APIClient) -> None:
    info = load_provider(client.base_url)
    if info:
        ok = "🟢" if info.get("available") else "🟡 (fallback)"
        st.caption(f"AI: **{info.get('provider','?')}** · {info.get('model','?')} {ok}")


def render_auth(client: APIClient, pack: dict) -> None:
    with st.sidebar:
        sidebar_brand(pack)
        provider_badge(client)
        mode = st.radio("Account", ["Login", "Register"], label_visibility="collapsed")

    theme.hero(pack.get("icon", "🛡️"), pack.get("name", "STATUS 200"), pack.get("tagline", ""))
    if pack.get("landing"):
        st.markdown(pack["landing"])
    if pack.get("crisis_note"):
        st.warning(pack["crisis_note"])

    if mode == "Login":
        login.render(client, pack)
    else:
        register.render(client, pack)


def render_app(client: APIClient, pack: dict) -> None:
    user = st.session_state.user or {}
    pages = {
        "📊 Dashboard": dashboard,
        "📝 Submit Incident": submit_incident,
        "🗂️ Incident History": history,
        "🤖 AI Assistant": assistant,
        "📄 Document Q&A": documents,
    }
    if user.get("role") == "admin":
        pages["🛠️ Admin"] = admin

    with st.sidebar:
        sidebar_brand(pack)
        provider_badge(client)
        st.divider()
        choice = st.radio("Navigate", list(pages.keys()), label_visibility="collapsed")
        st.divider()
        st.markdown(f"**{user.get('full_name') or user.get('email','')}**")
        st.caption(f"Role: {user.get('role','user')}")
        if st.button("Log out", use_container_width=True):
            logout()
            st.rerun()

    module = pages[choice]
    try:
        module.render(client, st.session_state.token, pack, user)
    except APIError as exc:
        if exc.status_code == 401:
            st.warning("Session expired — please log in again.")
            logout()
            st.rerun()
        else:
            st.error(f"Request failed: {exc}")


def main() -> None:
    ensure_state()
    client = APIClient()
    pack = load_pack(client.base_url)
    theme.apply_theme(pack)

    if not st.session_state.token:
        render_auth(client, pack)
    else:
        render_app(client, pack)


if __name__ == "__main__":
    main()
