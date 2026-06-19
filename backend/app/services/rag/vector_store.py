"""ChromaDB wrapper.

Embeddings run client-side (in this backend) via either the built-in MiniLM
model (`EMBEDDING_PROVIDER=local`, no API key) or OpenAI embeddings. All imports
are lazy so the core API boots even if Chroma is briefly unavailable.
"""
from __future__ import annotations

import logging
from functools import lru_cache
from typing import Any

from app.core.config import settings

logger = logging.getLogger("rag.vector_store")


@lru_cache
def _embedding_function():
    from chromadb.utils import embedding_functions

    if settings.embedding_provider == "openai" and settings.openai_api_key:
        logger.info("Using OpenAI embeddings (%s)", settings.embedding_model)
        return embedding_functions.OpenAIEmbeddingFunction(
            api_key=settings.openai_api_key,
            model_name=settings.embedding_model,
        )
    logger.info("Using local default embeddings (all-MiniLM-L6-v2)")
    return embedding_functions.DefaultEmbeddingFunction()


@lru_cache
def _client():
    import chromadb

    return chromadb.HttpClient(host=settings.chroma_host, port=settings.chroma_port)


def get_collection(name: str):
    return _client().get_or_create_collection(
        name=name, embedding_function=_embedding_function()
    )


def add_chunks(
    collection_name: str,
    ids: list[str],
    documents: list[str],
    metadatas: list[dict[str, Any]],
) -> None:
    collection = get_collection(collection_name)
    collection.add(ids=ids, documents=documents, metadatas=metadatas)


def query(collection_name: str, query_text: str, k: int = 4) -> list[tuple[str, dict, float]]:
    collection = get_collection(collection_name)
    res = collection.query(query_texts=[query_text], n_results=k)
    docs = (res.get("documents") or [[]])[0]
    metas = (res.get("metadatas") or [[]])[0]
    dists = (res.get("distances") or [[None] * len(docs)])[0]
    return list(zip(docs, metas, dists))


def delete_collection(name: str) -> None:
    try:
        _client().delete_collection(name)
    except Exception as exc:  # noqa: BLE001
        logger.warning("delete_collection(%s) failed: %s", name, exc)


def ping() -> bool:
    try:
        _client().heartbeat()
        return True
    except Exception:  # noqa: BLE001
        return False
