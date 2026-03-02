from __future__ import annotations

import subprocess

import pytest

from app.infrastructure.filesystem_repository import FileSystemRepository
from app.services.robot_executor import RobotExecutor


class _FakeCompletedProcess:
    def __init__(self, returncode: int, stdout: str, stderr: str) -> None:
        self.returncode = returncode
        self.stdout = stdout
        self.stderr = stderr


def test_run_success(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    repository = FileSystemRepository(str(tmp_path))
    path = repository.save_test("*** Test Cases ***\nCaso\n    Log    ok", file_name="demo")

    def _fake_run(*args, **kwargs):
        return _FakeCompletedProcess(0, "OK", "")

    monkeypatch.setattr(subprocess, "run", _fake_run)
    executor = RobotExecutor(repository=repository, timeout_seconds=30)

    result = executor.run(path.name)

    assert result.success is True
    assert result.return_code == 0


def test_run_timeout(monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
    repository = FileSystemRepository(str(tmp_path))
    path = repository.save_test("*** Test Cases ***\nCaso\n    Log    ok", file_name="demo")

    def _fake_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="robot", timeout=1)

    monkeypatch.setattr(subprocess, "run", _fake_timeout)
    executor = RobotExecutor(repository=repository, timeout_seconds=1)

    with pytest.raises(TimeoutError):
        executor.run(path.name)
