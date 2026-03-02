from __future__ import annotations

from fastapi import APIRouter, Depends

from app.api.deps import get_ollama_service
from app.domain.schemas import ApiMessage
from app.services.ollama_service import OllamaService

router = APIRouter(prefix="/api/llm", tags=["llm"])


@router.get("/health", response_model=ApiMessage)
def llm_health(service: OllamaService = Depends(get_ollama_service)) -> ApiMessage:
    healthy = service.health_check()
    return ApiMessage(message="ok" if healthy else "unavailable")


@router.get("/models", response_model=list[str])
def llm_models(service: OllamaService = Depends(get_ollama_service)) -> list[str]:
    return service.list_models()
