from __future__ import annotations

import pytest

from app.infrastructure.filesystem_repository import FileSystemRepository
from app.services.robot_generator import RobotGenerator


class _FakeLLM:
    def generate(self, prompt: str) -> str:
        return """
```robot
*** Settings ***
Library    BuiltIn

*** Test Cases ***
Fluxo Básico
    Log    ok
```
"""


def test_remove_markdown() -> None:
    content = RobotGenerator.remove_markdown("```robot\n*** Test Cases ***\nCaso\n```")
    assert content.startswith("*** Test Cases ***")


def test_generate_and_save(tmp_path) -> None:
    repository = FileSystemRepository(str(tmp_path))
    generator = RobotGenerator(llm_service=_FakeLLM(), repository=repository)

    result = generator.generate("Criar teste")

    assert result.file_name.endswith(".robot")
    assert "*** Test Cases ***" in result.content


def test_validate_structure_error() -> None:
    with pytest.raises(ValueError):
        RobotGenerator.validate_structure("sem estrutura")
