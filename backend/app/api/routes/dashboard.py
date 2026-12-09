from pathlib import Path

from fastapi import APIRouter, Request

from app.schemas.task import DashboardSummary
from app.services.dashboard import get_dashboard_summary


router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def dashboard_summary(request: Request) -> DashboardSummary:
    return get_dashboard_summary(Path(request.app.state.database_path))
