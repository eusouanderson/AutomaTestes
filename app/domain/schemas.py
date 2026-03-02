from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class GenerateTestRequest(BaseModel):
    prompt: str = Field(min_length=5)
    file_name: str | None = None


class GenerateTestResponse(BaseModel):
    file_name: str
    file_path: str
    content: str
    created_at: datetime | None = None


class ExecuteTestRequest(BaseModel):
    file_name: str
    background: bool = False


class ExecuteTestResponse(BaseModel):
    file_name: str
    return_code: int
    stdout: str
    stderr: str
    duration_seconds: float
    success: bool


class ApiMessage(BaseModel):
    message: str
