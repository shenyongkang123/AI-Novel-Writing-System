"""变更记录路由。"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import ChangeRecord
from app.schemas.api import ChangeRecordResp

router = APIRouter()


@router.get("/by-chapter/{chapter_id}", response_model=list[ChangeRecordResp])
async def list_changes_by_chapter(chapter_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ChangeRecord)
        .where(ChangeRecord.chapter_id == chapter_id)
        .order_by(ChangeRecord.id)
    )
    return result.scalars().all()


@router.get("/by-project/{project_id}", response_model=list[ChangeRecordResp])
async def list_changes_by_project(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ChangeRecord)
        .where(ChangeRecord.project_id == project_id)
        .order_by(ChangeRecord.id.desc())
        .limit(200)
    )
    return result.scalars().all()
