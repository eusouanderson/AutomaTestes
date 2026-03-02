from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(slots=True)
class GeneratedTest:
    file_name: str
    file_path: str
    content: str
    created_at: datetime


@dataclass(slots=True)
class ExecutionResult:
    file_name: str
    return_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    success: bool
