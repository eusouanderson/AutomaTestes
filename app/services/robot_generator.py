from __future__ import annotations

import re
from datetime import datetime

from app.domain.interfaces.llm_interface import LLMService
from app.domain.models import GeneratedTest
from app.infrastructure.filesystem_repository import FileSystemRepository


class RobotGenerator:
    """Coordinates test generation lifecycle: generate, sanitize, validate and persist."""

    def __init__(self, llm_service: LLMService, repository: FileSystemRepository) -> None:
        self.llm_service = llm_service
        self.repository = repository

    @staticmethod
    def remove_markdown(content: str) -> str:
        text = content.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:robot)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
        return text.strip()

    @staticmethod
    def validate_structure(content: str) -> None:
        if "*** Test Cases ***" not in content:
            raise ValueError("Estrutura inválida: seção *** Test Cases *** não encontrada")

    def generate(self, prompt: str, file_name: str | None = None) -> GeneratedTest:
        if not prompt.strip():
            raise ValueError("Prompt não pode ser vazio")

        raw_content = self.llm_service.generate(prompt)
        clean_content = self.remove_markdown(raw_content)
        self.validate_structure(clean_content)

        saved_path = self.repository.save_test(clean_content, file_name=file_name)
        return GeneratedTest(
            file_name=saved_path.name,
            file_path=str(saved_path),
            content=clean_content,
            created_at=datetime.now(),
        )
