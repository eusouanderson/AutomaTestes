from __future__ import annotations

import logging

import httpx

from app.domain.interfaces.llm_interface import LLMService


class OllamaService(LLMService):
    """LLM provider implementation backed by Ollama HTTP API."""

    def __init__(self, base_url: str, model: str, timeout_seconds: int) -> None:
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout_seconds = timeout_seconds
        self.logger = logging.getLogger(self.__class__.__name__)

    def _build_prompt(self, user_prompt: str) -> str:
        return (
            "Você é especialista em Robot Framework. Retorne apenas conteúdo válido de arquivo .robot, "
            "sem markdown. Inclua seções Settings, Variables, Test Cases e Keywords quando aplicável. "
            "Gere código limpo e reutilizável.\n\n"
            f"Requisito:\n{user_prompt.strip()}"
        )

    def _pull_model(self) -> None:
        endpoint = f"{self.base_url}/api/pull"
        payload = {"name": self.model, "stream": False}
        with httpx.Client(timeout=self.timeout_seconds) as client:
            response = client.post(endpoint, json=payload)
            if response.status_code >= 400:
                detail = self._extract_error(response) or response.text
                raise RuntimeError(
                    f"Falha ao baixar modelo '{self.model}' no Ollama: {detail}"
                )

    @staticmethod
    def _extract_error(response: httpx.Response) -> str:
        try:
            data = response.json()
            return str(data.get("error") or "")
        except Exception:
            return ""

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.model,
            "prompt": self._build_prompt(prompt),
            "stream": False,
        }
        endpoint = f"{self.base_url}/api/generate"

        try:
            with httpx.Client(timeout=self.timeout_seconds) as client:
                response = client.post(endpoint, json=payload)
                if response.status_code == 404:
                    error_message = self._extract_error(response).lower()
                    if "model" in error_message and "not found" in error_message:
                        self.logger.warning(
                            "Modelo não encontrado no Ollama, iniciando pull",
                            extra={"model": self.model},
                        )
                        self._pull_model()
                        response = client.post(endpoint, json=payload)

                response.raise_for_status()
                data = response.json()
        except RuntimeError:
            raise
        except httpx.HTTPError as exc:
            self.logger.error("Erro na chamada Ollama", extra={"endpoint": endpoint, "error": str(exc)})
            raise RuntimeError("Falha na comunicação com Ollama") from exc

        content = data.get("response", "").strip()
        if not content:
            raise RuntimeError("Ollama retornou resposta vazia")

        self.logger.info("Texto gerado com sucesso", extra={"model": self.model})
        return content

    def health_check(self) -> bool:
        endpoint = f"{self.base_url}/api/tags"
        try:
            with httpx.Client(timeout=10) as client:
                response = client.get(endpoint)
                response.raise_for_status()
        except httpx.HTTPError:
            return False
        return True

    def list_models(self) -> list[str]:
        endpoint = f"{self.base_url}/api/tags"
        with httpx.Client(timeout=10) as client:
            response = client.get(endpoint)
            response.raise_for_status()
            data = response.json()
        return [model["name"] for model in data.get("models", []) if model.get("name")]
