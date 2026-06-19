"""Thin REST wrapper around the FastAPI backend."""
from __future__ import annotations

import os
from typing import Any, Optional

import requests

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
TIMEOUT = float(os.getenv("API_TIMEOUT", "90"))


class APIError(Exception):
    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class APIClient:
    def __init__(self, base_url: str = API_BASE_URL):
        self.base_url = base_url.rstrip("/")

    # ---- internals ------------------------------------------------------
    def _headers(self, token: Optional[str]) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"} if token else {}

    def _handle(self, resp: requests.Response) -> Any:
        if resp.status_code == 204:
            return None
        if resp.ok:
            try:
                return resp.json()
            except ValueError:
                return resp.text
        # error path — surface backend detail when present
        detail = None
        try:
            detail = resp.json().get("detail")
        except Exception:
            detail = resp.text
        if isinstance(detail, list) and detail:
            detail = detail[0].get("msg", str(detail))
        raise APIError(str(detail or f"HTTP {resp.status_code}"), resp.status_code)

    def _get(self, path, token=None, **kw):
        return self._handle(requests.get(self.base_url + path, headers=self._headers(token), timeout=TIMEOUT, **kw))

    def _post(self, path, token=None, **kw):
        return self._handle(requests.post(self.base_url + path, headers=self._headers(token), timeout=TIMEOUT, **kw))

    def _patch(self, path, token=None, **kw):
        return self._handle(requests.patch(self.base_url + path, headers=self._headers(token), timeout=TIMEOUT, **kw))

    def _delete(self, path, token=None, **kw):
        return self._handle(requests.delete(self.base_url + path, headers=self._headers(token), timeout=TIMEOUT, **kw))

    # ---- health / meta --------------------------------------------------
    def health(self) -> Any:
        return self._get("/health")

    def get_pack(self) -> dict:
        return self._get("/meta/pack")

    def list_packs(self) -> list:
        return self._get("/meta/packs")

    def provider(self) -> dict:
        return self._get("/meta/provider")

    # ---- auth -----------------------------------------------------------
    def register(self, email: str, password: str, full_name: str = "") -> dict:
        return self._post("/auth/register", json={"email": email, "password": password, "full_name": full_name})

    def login(self, email: str, password: str) -> str:
        data = {"username": email, "password": password}
        resp = self._post("/auth/login", data=data)
        return resp["access_token"]

    def me(self, token: str) -> dict:
        return self._get("/auth/me", token=token)

    # ---- incidents ------------------------------------------------------
    def create_incident(self, token: str, payload: dict) -> dict:
        return self._post("/incidents", token=token, json=payload)

    def list_incidents(self, token: str, **filters) -> list:
        params = {k: v for k, v in filters.items() if v}
        return self._get("/incidents", token=token, params=params)

    def get_incident(self, token: str, incident_id: int) -> dict:
        return self._get(f"/incidents/{incident_id}", token=token)

    def update_incident(self, token: str, incident_id: int, payload: dict) -> dict:
        return self._patch(f"/incidents/{incident_id}", token=token, json=payload)

    def delete_incident(self, token: str, incident_id: int) -> None:
        return self._delete(f"/incidents/{incident_id}", token=token)

    def analyze(self, token: str, title: str, description: str = "") -> dict:
        return self._post("/analysis/analyze", token=token, json={"title": title, "description": description})

    # ---- dashboard ------------------------------------------------------
    def dashboard_stats(self, token: str) -> dict:
        return self._get("/dashboard/stats", token=token)

    def admin_stats(self, token: str) -> dict:
        return self._get("/dashboard/admin", token=token)

    # ---- users (admin) --------------------------------------------------
    def list_users(self, token: str) -> list:
        return self._get("/users", token=token)

    def update_user(self, token: str, user_id: int, payload: dict) -> dict:
        return self._patch(f"/users/{user_id}", token=token, json=payload)

    # ---- chat -----------------------------------------------------------
    def create_conversation(self, token: str, kind: str = "assistant", title: str | None = None, document_id: int | None = None) -> dict:
        return self._post("/chat/conversations", token=token, json={"kind": kind, "title": title, "document_id": document_id})

    def list_conversations(self, token: str) -> list:
        return self._get("/chat/conversations", token=token)

    def get_messages(self, token: str, conversation_id: int) -> list:
        return self._get(f"/chat/conversations/{conversation_id}/messages", token=token)

    def send_message(self, token: str, conversation_id: int, content: str) -> dict:
        return self._post(f"/chat/conversations/{conversation_id}/messages", token=token, json={"content": content})

    # ---- documents ------------------------------------------------------
    def upload_document(self, token: str, file_bytes: bytes, filename: str) -> dict:
        files = {"file": (filename, file_bytes, "application/pdf")}
        return self._post("/documents/upload", token=token, files=files)

    def list_documents(self, token: str) -> list:
        return self._get("/documents", token=token)

    def ask_document(self, token: str, document_id: int, question: str) -> dict:
        return self._post(f"/documents/{document_id}/ask", token=token, json={"question": question})

    def delete_document(self, token: str, document_id: int) -> None:
        return self._delete(f"/documents/{document_id}", token=token)
