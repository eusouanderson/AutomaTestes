from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.infrastructure.filesystem_repository import FileSystemRepository
from app.services.ollama_service import OllamaService
from app.services.robot_executor import RobotExecutor
from app.services.robot_generator import RobotGenerator


@lru_cache
def get_repository() -> FileSystemRepository:
    settings = get_settings()
    return FileSystemRepository(base_dir=settings.generated_tests_dir)


@lru_cache
def get_ollama_service() -> OllamaService:
    settings = get_settings()
    return OllamaService(
        base_url=settings.ollama_base_url,
        model=settings.ollama_model,
        timeout_seconds=settings.ollama_timeout,
    )


@lru_cache
def get_robot_generator() -> RobotGenerator:
    return RobotGenerator(llm_service=get_ollama_service(), repository=get_repository())


@lru_cache
def get_robot_executor() -> RobotExecutor:
    settings = get_settings()
    return RobotExecutor(repository=get_repository(), timeout_seconds=settings.robot_exec_timeout)
