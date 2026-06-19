from __future__ import annotations

import pandas as pd
import streamlit as st

from api_client import APIError


def render(client, token, pack, user) -> None:
    st.header("📄 Document Q&A")
    st.caption("Upload a PDF, then ask questions answered straight from its contents (RAG).")

    upload = st.file_uploader("Upload a PDF", type=["pdf"])
    if upload is not None:
        if st.button(f"Process “{upload.name}”"):
            try:
                with st.spinner("Chunking, embedding and indexing…"):
                    doc = client.upload_document(token, upload.getvalue(), upload.name)
                st.success(f"Processed into {doc['num_chunks']} chunks. Ready to chat!")
            except APIError as exc:
                st.error(f"Upload failed: {exc}")

    try:
        docs = client.list_documents(token)
    except APIError as exc:
        st.error(f"Could not load documents: {exc}")
        return

    if not docs:
        st.info("No documents yet — upload a PDF to get started.")
        return

    st.dataframe(
        pd.DataFrame(
            [
                {
                    "ID": d["id"],
                    "File": d["filename"],
                    "Chunks": d["num_chunks"],
                    "Status": d["status"],
                    "Uploaded": (d.get("created_at") or "")[:10],
                }
                for d in docs
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )

    ready = {f"#{d['id']} · {d['filename']}": d for d in docs if d["status"] == "ready"}
    if not ready:
        st.warning("No documents are ready for questions yet.")
        return

    label = st.selectbox("Choose a document", list(ready.keys()))
    doc = ready[label]

    cols = st.columns([4, 1])
    with cols[1]:
        if st.button("🗑️ Delete", use_container_width=True):
            try:
                client.delete_document(token, doc["id"])
                st.session_state.pop(f"docchat_{doc['id']}", None)
                st.rerun()
            except APIError as exc:
                st.error(f"Delete failed: {exc}")

    key = f"docchat_{doc['id']}"
    msgs = st.session_state.setdefault(key, [])
    for m in msgs:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    question = st.chat_input("Ask about this document…")
    if question:
        msgs.append({"role": "user", "content": question})
        try:
            with st.spinner("Searching the document…"):
                resp = client.ask_document(token, doc["id"], question)
            answer = resp.get("answer", "")
            sources = resp.get("sources") or []
            if sources:
                answer += "\n\n_Sources: " + ", ".join(sources) + "_"
        except APIError as exc:
            answer = f"⚠️ Could not answer: {exc}"
        msgs.append({"role": "assistant", "content": answer})
        st.rerun()
