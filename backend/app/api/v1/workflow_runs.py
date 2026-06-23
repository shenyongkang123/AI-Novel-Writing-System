"""工作流运行记录路由。"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import WorkflowRun
from app.schemas.api import WorkflowRunResp

router = APIRouter()


@router.get("", response_model=list[WorkflowRunResp])
async def list_workflow_runs(
    project_id: int | None = None,
    chapter_id: int | None = None,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    stmt = select(WorkflowRun).order_by(WorkflowRun.id.desc()).limit(limit)
    if project_id is not None:
        stmt = stmt.where(WorkflowRun.project_id == project_id)
    if chapter_id is not None:
        stmt = stmt.where(WorkflowRun.chapter_id == chapter_id)
    result = await db.execute(stmt)
    return result.scalars().all()
