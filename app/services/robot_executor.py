from __future__ import annotations

import subprocess
import time

from app.domain.models import ExecutionResult
from app.infrastructure.filesystem_repository import FileSystemRepository


class RobotExecutor:
    """Executes Robot Framework test files through subprocess and captures run metadata."""

    def __init__(self, repository: FileSystemRepository, timeout_seconds: int) -> None:
        self.repository = repository
        self.timeout_seconds = timeout_seconds

    def run(self, file_name: str) -> ExecutionResult:
        test_file = self.repository.resolve_test_path(file_name)

        start = time.perf_counter()
        try:
            process = subprocess.run(
                ["robot", str(test_file)],
                capture_output=True,
                text=True,
                timeout=self.timeout_seconds,
            )
        except subprocess.TimeoutExpired as exc:
            raise TimeoutError(
                f"Execução excedeu timeout de {self.timeout_seconds}s para {file_name}"
            ) from exc
        duration = time.perf_counter() - start

        return ExecutionResult(
            file_name=file_name,
            return_code=process.returncode,
            stdout=process.stdout,
            stderr=process.stderr,
            duration_seconds=round(duration, 3),
            success=process.returncode == 0,
        )
