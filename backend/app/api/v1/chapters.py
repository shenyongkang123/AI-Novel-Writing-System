"""章节路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import Chapter, ChapterVersion, Volume
from app.schemas.api import ChapterResp, ChapterUpdate, ChapterVersionResp

router = APIRouter()


@router.get("/by-volume/{volume_id}", response_model=list[ChapterResp])
async def list_chapters(volume_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Chapter).where(Chapter.volume_id == volume_id).order_by(Chapter.chapter_no)
    )
    return result.scalars().all()


@router.get("/by-project/{project_id}", response_model=list[ChapterResp])
async def list_chapters_by_project(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Chapter)
        .join(Volume, Chapter.volume_id == Volume.id)
        .where(Volume.project_id == project_id)
        .order_by(Chapter.chapter_no)
    )
    return result.scalars().all()


@router.get("/{chapter_id}", response_model=ChapterResp)
async def get_chapter(chapter_id: int, db: AsyncSession = Depends(get_db)):
    chapter = await db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "章节不存在")
    return chapter


@router.patch("/{chapter_id}", response_model=ChapterResp)
async def update_chapter(
    chapter_id: int, body: ChapterUpdate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    chapter = await db.get(Chapter, chapter_id)
    if not chapter:
        raise HTTPException(404, "章节不存在")
    async with get_write_session() as wdb:
        c = await wdb.get(Chapter, chapter_id)
        data = body.model_dump(exclude_unset=True)
        if "content" in data and data["content"] is not None:
            data["word_count"] = len(data["content"])
        for k, val in data.items():
            setattr(c, k, val)
        await wdb.flush()
        await wdb.refresh(c)
        return ChapterResp.model_validate(c)


@router.get("/{chapter_id}/versions", response_model=list[ChapterVersionResp])
async def list_versions(chapter_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ChapterVersion)
        .where(ChapterVersion.chapter_id == chapter_id)
        .order_by(ChapterVersion.version_no)
    )
    return result.scalars().all()
