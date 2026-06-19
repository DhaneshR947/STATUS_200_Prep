"""RAG pipeline: save PDF → chunk (LangChain) → embed+store (Chroma) → retrieve →
answer with the active LLM provider."""
from __future__ import annotations

import logging
import os
import uuid
from typing import Optional

from app.core.config import settings
from app.services.ai.factory import get_provider
from app.services.rag import vector_store

logger = logging.getLogger("rag.service")


def collection_name_for(document_id: int) -> str:
    return f"doc_{document_id}"


def save_upload(file_bytes: bytes, filename: str) -> str:
    os.makedirs(settings.upload_dir, exist_ok=True)
    safe = f"{uuid.uuid4().hex}_{os.path.basename(filename)}"
    path = os.path.join(settings.upload_dir, safe)
    with open(path, "wb") as fh:
        fh.write(file_bytes)
    return path


def load_and_chunk(path: str) -> list[dict]:
    """Use LangChain to load a PDF and split it into overlapping chunks."""
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    loader = PyPDFLoader(path)
    pages = loader.load()
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.rag_chunk_size,
        chunk_overlap=settings.rag_chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    docs = splitter.split_documents(pages)
    chunks: list[dict] = []
    for i, d in enumerate(docs):
        text = (d.page_content or "").strip()
        if not text:
            continue
        chunks.append(
            {"text": text, "page": int(d.metadata.get("page", 0)) + 1, "chunk": i}
        )
    return chunks


def ingest(document_id: int, file_path: str) -> int:
    """Chunk a PDF and store embeddings; returns the number of chunks stored."""
    chunks = load_and_chunk(file_path)
    if not chunks:
        return 0
    name = collection_name_for(document_id)
    ids = [f"{name}_{c['chunk']}" for c in chunks]
    documents = [c["text"] for c in chunks]
    metadatas = [
        {"page": c["page"], "chunk": c["chunk"], "document_id": document_id}
        for c in chunks
    ]
    vector_store.add_chunks(name, ids, documents, metadatas)
    logger.info("Ingested %d chunks for document %s", len(chunks), document_id)
    return len(chunks)


def answer(
    document_id: int, question: str, k: Optional[int] = None
) -> tuple[str, list[str]]:
    """Retrieve relevant chunks and answer the question, returning page sources."""
    name = collection_name_for(document_id)
    k = k or settings.rag_top_k
    hits = vector_store.query(name, question, k=k)
    if not hits:
        return ("I couldn't find anything relevant in this document.", [])

    context_parts, sources = [], []
    for text, meta, _dist in hits:
        page = (meta or {}).get("page", "?")
        context_parts.append(f"[page {page}]\n{text}")
        sources.append(f"Page {page}")
    context = "\n\n---\n\n".join(context_parts)

    system = (
        "You are a precise document assistant. Answer ONLY using the provided "
        "context. If the answer is not in the context, say you don't know. Always "
        "cite the page number(s) you used."
    )
    prompt = (
        f"Context from the document:\n{context}\n\n"
        f"Question: {question}\n\nAnswer concisely and cite page numbers."
    )

    provider = get_provider()
    try:
        if not provider.is_available():
            raise RuntimeError("provider unavailable")
        out = provider.complete(prompt, system=system, temperature=0.1, max_tokens=600)
        ans = out.strip() or "I couldn't generate an answer from the document."
    except Exception as exc:  # noqa: BLE001
        logger.warning("RAG answer failed (%s); returning top passage.", exc)
        ans = (
            "The AI service is unavailable, but here is the most relevant passage "
            f"I found:\n\n{hits[0][0]}"
        )

    unique_sources = list(dict.fromkeys(sources))
    return ans, unique_sources


def delete(document_id: int) -> None:
    vector_store.delete_collection(collection_name_for(document_id))
