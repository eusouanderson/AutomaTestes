from __future__ import annotations

import httpx
import pytest

from app.services.ollama_service import OllamaService


class _FakeResponse:
    def __init__(self, payload: dict, status_code: int = 200) -> None:
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self) -> None:
        if self.status_code >= 400:
            raise httpx.HTTPStatusError("error", request=None, response=None)

    def json(self) -> dict:
        return self._payload


class _FakeClient:
    def __init__(self, timeout: int) -> None:
        self.timeout = timeout

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def post(self, endpoint: str, json: dict) -> _FakeResponse:
        return _FakeResponse({"response": "*** Test Cases ***\nCaso\n    Log    ok"})

    def get(self, endpoint: str) -> _FakeResponse:
        return _FakeResponse({"models": [{"name": "qwen2.5-coder:7b"}]})


def test_generate_success(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(httpx, "Client", _FakeClient)
    service = OllamaService("http://ollama:11434", "qwen2.5-coder:7b", 30)

    content = service.generate("Gerar teste de login")

    assert "*** Test Cases ***" in content


def test_list_models(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(httpx, "Client", _FakeClient)
    service = OllamaService("http://ollama:11434", "qwen2.5-coder:7b", 30)

    models = service.list_models()

    assert models == ["qwen2.5-coder:7b"]
