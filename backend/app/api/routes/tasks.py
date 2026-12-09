from pathlib import Path

from fastapi import APIRouter, HTTPException, Request
from fastapi import Path as PathParameter

from app.schemas.task import (
    CreateTaskRequest,
    TaskListResponse,
    TaskResponse,
    UpdateTaskRequest,
)
from app.services import tasks as task_service


router = APIRouter(prefix="/tasks", tags=["tasks"])


def _database_path(request: Request) -> Path:
    return request.app.state.database_path


@router.post("", response_model=TaskResponse, status_code=201)
def create_task(payload: CreateTaskRequest, request: Request) -> TaskResponse:
    return task_service.create_task(_database_path(request), payload)


@router.get("", response_model=TaskListResponse)
def list_tasks(request: Request) -> TaskListResponse:
    return TaskListResponse(items=task_service.list_tasks(_database_path(request)))


@router.get("/{task_id}", response_model=TaskResponse)
def get_task(
    request: Request,
    task_id: int = PathParameter(ge=1),
) -> TaskResponse:
    task = task_service.get_task(_database_path(request), task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task


@router.patch("/{task_id}", response_model=TaskResponse)
def update_task(
    payload: UpdateTaskRequest,
    request: Request,
    task_id: int = PathParameter(ge=1),
) -> TaskResponse:
    task = task_service.update_task(_database_path(request), task_id, payload)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task


@router.post("/{task_id}/complete", response_model=TaskResponse)
def complete_task(
    request: Request,
    task_id: int = PathParameter(ge=1),
) -> TaskResponse:
    task = task_service.complete_task(_database_path(request), task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found.")
    return task
