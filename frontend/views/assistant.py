from __future__ import annotations

import streamlit as st

from api_client import APIError


def render(client, token, pack, user) -> None:
    st.header(f"🤖 {pack.get('name', 'AI')} Assistant")
    st.caption(pack.get("tagline", "Ask me anything related to this service."))
    if pack.get("crisis_note"):
        st.warning(pack["crisis_note"])

    # Lazily create a backing conversation on the server.
    if not st.session_state.get("assistant_convo"):
        try:
            convo = client.create_conversation(token, kind="assistant", title="Assistant chat")
            st.session_state.assistant_convo = convo["id"]
            st.session_state.assistant_msgs = []
        except APIError as exc:
            st.error(f"Could not start a conversation: {exc}")
            return

    convo_id = st.session_state.assistant_convo
    msgs = st.session_state.setdefault("assistant_msgs", [])

    col1, col2 = st.columns([4, 1])
    with col2:
        if st.button("🗑️ New chat", use_container_width=True):
            st.session_state.pop("assistant_convo", None)
            st.session_state.pop("assistant_msgs", None)
            st.rerun()

    for m in msgs:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    prompt = st.chat_input("Type your message…")
    if prompt:
        msgs.append({"role": "user", "content": prompt})
        try:
            with st.spinner("Thinking…"):
                resp = client.send_message(token, convo_id, prompt)
            reply = resp.get("reply", {}).get("content", "")
        except APIError as exc:
            reply = f"⚠️ Sorry, something went wrong: {exc}"
        msgs.append({"role": "assistant", "content": reply})
        st.rerun()
