from __future__ import annotations

import subprocess

import uvicorn
from fastapi import Depends, FastAPI, Form, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.api.deps import get_repository, get_robot_executor, get_robot_generator
from app.api.routes.execution import router as execution_router
from app.api.routes.llm import router as llm_router
from app.api.routes.tests import router as tests_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.infrastructure.filesystem_repository import FileSystemRepository
from app.services.robot_executor import RobotExecutor
from app.services.robot_generator import RobotGenerator

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name)
app.include_router(llm_router)
app.include_router(tests_router)
app.include_router(execution_router)

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


@app.get("/", response_class=HTMLResponse)
def index(request: Request, repository: FileSystemRepository = Depends(get_repository)) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"tests": repository.list_tests(), "generated_content": "", "logs": ""},
    )


@app.post("/ui/generate", response_class=HTMLResponse)
def ui_generate(
    request: Request,
    prompt: str = Form(...),
    file_name: str | None = Form(default=None),
    generator: RobotGenerator = Depends(get_robot_generator),
    repository: FileSystemRepository = Depends(get_repository),
) -> HTMLResponse:
    is_hx = request.headers.get("HX-Request") == "true"
    try:
        generated = generator.generate(prompt=prompt, file_name=file_name)
    except Exception as exc:
        error_html = f"<div class='status error'>Erro ao gerar teste: {exc}</div>"
        if is_hx:
            return HTMLResponse(content=error_html, status_code=200)
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "tests": repository.list_tests(),
                "generated_content": "",
                "logs": str(exc),
                "status_message": f"Erro ao gerar teste: {exc}",
            },
            status_code=400,
        )

    tests_html = f"<ul>{''.join(f'<li>{name}</li>' for name in repository.list_tests())}</ul>"
    html = (
        f"<div class='status ok'>Gerado: {generated.file_name}</div>"
        f"<pre>{generated.content}</pre>"
        f"<div class='logs'>Arquivo salvo em: {generated.file_path}</div>"
        f"{tests_html}"
    )
    if not is_hx:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "tests": repository.list_tests(),
                "generated_content": generated.content,
                "logs": f"Arquivo salvo em: {generated.file_path}",
                "status_message": f"Gerado: {generated.file_name}",
            },
        )
    return HTMLResponse(content=html)


@app.post("/ui/execute", response_class=HTMLResponse)
def ui_execute(
    request: Request,
    file_name: str = Form(...),
    executor: RobotExecutor = Depends(get_robot_executor),
    repository: FileSystemRepository = Depends(get_repository),
) -> HTMLResponse:
    is_hx = request.headers.get("HX-Request") == "true"
    try:
        result = executor.run(file_name)
    except Exception as exc:
        error_html = f"<div class='status error'>Erro na execução: {exc}</div>"
        if is_hx:
            return HTMLResponse(content=error_html, status_code=200)
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "tests": repository.list_tests(),
                "generated_content": "",
                "logs": str(exc),
                "status_message": f"Erro na execução: {exc}",
            },
            status_code=400,
        )

    status = "ok" if result.success else "error"
    html = (
        f"<div class='status {status}'>Execução: {'Sucesso' if result.success else 'Falha'}</div>"
        f"<div class='logs'><strong>stdout</strong><pre>{result.stdout}</pre></div>"
        f"<div class='logs'><strong>stderr</strong><pre>{result.stderr}</pre></div>"
        f"<div class='logs'>Código: {result.return_code} | Tempo: {result.duration_seconds}s</div>"
    )
    if not is_hx:
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "tests": repository.list_tests(),
                "generated_content": "",
                "logs": f"{result.stdout}\n{result.stderr}",
                "status_message": (
                    f"Execução {'Sucesso' if result.success else 'Falha'}: "
                    f"código {result.return_code} em {result.duration_seconds}s"
                ),
            },
        )
    return HTMLResponse(content=html)


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
    return Response(status_code=204)


def start() -> None:
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=False)


def dev() -> None:
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)


def run_tests() -> None:
    raise SystemExit(subprocess.call(["pytest"]))


def run_lint() -> None:
    raise SystemExit(subprocess.call(["ruff", "check", "."]))


if __name__ == "__main__":
    start()
