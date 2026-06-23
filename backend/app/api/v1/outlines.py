"""大纲路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import Outline, Project
from app.schemas.api import OutlineResp, OutlineUpdate

router = APIRouter()


@router.get("/by-project/{project_id}", response_model=OutlineResp)
async def get_outline_by_project(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Outline).where(Outline.project_id == project_id).order_by(Outline.version.desc())
    )
    outline = result.scalars().first()
    if not outline:
        raise HTTPException(404, "该项目尚无大纲")
    return outline


@router.patch("/{outline_id}", response_model=OutlineResp)
async def update_outline(
    outline_id: int, body: OutlineUpdate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    outline = await db.get(Outline, outline_id)
    if not outline:
        raise HTTPException(404, "大纲不存在")
    async with get_write_session() as wdb:
        o = await wdb.get(Outline, outline_id)
        data = body.model_dump(exclude_unset=True)
        for k, v in data.items():
            setattr(o, k, v)
        await wdb.flush()
        await wdb.refresh(o)
        return OutlineResp.model_validate(o)
