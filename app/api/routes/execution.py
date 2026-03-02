from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.api.deps import get_robot_executor
from app.domain.schemas import ApiMessage, ExecuteTestRequest, ExecuteTestResponse
from app.services.robot_executor import RobotExecutor

router = APIRouter(prefix="/api/execution", tags=["execution"])


@router.post("/run", response_model=ExecuteTestResponse | ApiMessage)
def run_test(
    payload: ExecuteTestRequest,
    background_tasks: BackgroundTasks,
    executor: RobotExecutor = Depends(get_robot_executor),
) -> ExecuteTestResponse | ApiMessage:
    if payload.background:
        background_tasks.add_task(executor.run, payload.file_name)
        return ApiMessage(message=f"Execução agendada para {payload.file_name}")

    try:
        result = executor.run(payload.file_name)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except TimeoutError as exc:
        raise HTTPException(status_code=408, detail=str(exc)) from exc

    return ExecuteTestResponse(
        file_name=result.file_name,
        return_code=result.return_code,
        stdout=result.stdout,
        stderr=result.stderr,
        duration_seconds=result.duration_seconds,
        success=result.success,
    )
