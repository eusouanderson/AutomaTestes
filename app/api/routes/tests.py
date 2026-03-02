from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.api.deps import get_repository, get_robot_generator
from app.domain.schemas import GenerateTestRequest, GenerateTestResponse
from app.infrastructure.filesystem_repository import FileSystemRepository
from app.services.robot_generator import RobotGenerator

router = APIRouter(prefix="/api/tests", tags=["tests"])


@router.post("/generate", response_model=GenerateTestResponse)
def generate_test(
    payload: GenerateTestRequest,
    generator: RobotGenerator = Depends(get_robot_generator),
) -> GenerateTestResponse:
    try:
        generated = generator.generate(prompt=payload.prompt, file_name=payload.file_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return GenerateTestResponse(
        file_name=generated.file_name,
        file_path=generated.file_path,
        content=generated.content,
        created_at=generated.created_at,
    )


@router.get("", response_model=list[str])
def list_tests(repository: FileSystemRepository = Depends(get_repository)) -> list[str]:
    return repository.list_tests()


@router.get("/{file_name}", response_model=GenerateTestResponse)
def get_test(
    file_name: str,
    repository: FileSystemRepository = Depends(get_repository),
) -> GenerateTestResponse:
    try:
        content = repository.read_test(file_name)
        path = repository.resolve_test_path(file_name)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    return GenerateTestResponse(
        file_name=file_name,
        file_path=str(path),
        content=content,
        created_at=None,
    )
