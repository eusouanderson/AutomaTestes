from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path


class FileSystemRepository:
    """Persists and reads generated Robot test files from local storage."""

    def __init__(self, base_dir: str) -> None:
        self.base_path = Path(base_dir)
        self.base_path.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _slugify(value: str) -> str:
        normalized = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower())
        normalized = normalized.strip("-")
        return normalized[:80] if normalized else "robot-test"

    def save_test(self, content: str, file_name: str | None = None) -> Path:
        stem = self._slugify(file_name or "test")
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        target = self.base_path / f"{timestamp}-{stem}.robot"
        target.write_text(content + "\n", encoding="utf-8")
        return target

    def list_tests(self) -> list[str]:
        return sorted(path.name for path in self.base_path.glob("*.robot"))

    def read_test(self, file_name: str) -> str:
        path = self.base_path / file_name
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_name}")
        return path.read_text(encoding="utf-8")

    def resolve_test_path(self, file_name: str) -> Path:
        path = self.base_path / file_name
        if not path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_name}")
        return path
