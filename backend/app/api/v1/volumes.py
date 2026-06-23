"""卷与章纲路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import ChapterOutline, Outline, Volume
from app.schemas.api import (
    ChapterOutlineCreate,
    ChapterOutlineResp,
    ChapterOutlineUpdate,
    VolumeCreate,
    VolumeResp,
    VolumeUpdate,
)

router = APIRouter()


# ===== 卷 =====
@router.get("/by-project/{project_id}", response_model=list[VolumeResp])
async def list_volumes(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Volume).where(Volume.project_id == project_id).order_by(Volume.volume_no)
    )
    return result.scalars().all()


@router.post("", response_model=VolumeResp, status_code=201)
async def create_volume(body: VolumeCreate, db: AsyncSession = Depends(get_db)):
    from app.core.database import get_write_session

    # 找到项目的大纲
    result = await db.execute(select(Outline).where(Outline.project_id == body.project_id if hasattr(body, "project_id") else None))
    # VolumeCreate 没有 project_id，需通过 query param 传入；这里用 body.volume_no 创建
    raise HTTPException(501, "请使用 POST /outlines/{outline_id}/volumes 创建卷")


@router.get("/{volume_id}", response_model=VolumeResp)
async def get_volume(volume_id: int, db: AsyncSession = Depends(get_db)):
    volume = await db.get(Volume, volume_id)
    if not volume:
        raise HTTPException(404, "卷不存在")
    return volume


@router.patch("/{volume_id}", response_model=VolumeResp)
async def update_volume(
    volume_id: int, body: VolumeUpdate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    volume = await db.get(Volume, volume_id)
    if not volume:
        raise HTTPException(404, "卷不存在")
    async with get_write_session() as wdb:
        v = await wdb.get(Volume, volume_id)
        data = body.model_dump(exclude_unset=True)
        for k, val in data.items():
            setattr(v, k, val)
        await wdb.flush()
        await wdb.refresh(v)
        return VolumeResp.model_validate(v)


# ===== 章纲 =====
@router.get("/{volume_id}/chapter-outlines", response_model=list[ChapterOutlineResp])
async def list_chapter_outlines(volume_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ChapterOutline)
        .where(ChapterOutline.volume_id == volume_id)
        .order_by(ChapterOutline.chapter_no)
    )
    return result.scalars().all()


@router.post("/{volume_id}/chapter-outlines", response_model=ChapterOutlineResp, status_code=201)
async def create_chapter_outline(
    volume_id: int, body: ChapterOutlineCreate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    volume = await db.get(Volume, volume_id)
    if not volume:
        raise HTTPException(404, "卷不存在")
    async with get_write_session() as wdb:
        co = ChapterOutline(
            volume_id=volume_id,
            chapter_no=body.chapter_no,
            title=body.title,
        )
        wdb.add(co)
        await wdb.flush()
        await wdb.refresh(co)
        return ChapterOutlineResp.model_validate(co)


@router.patch("/chapter-outlines/{co_id}", response_model=ChapterOutlineResp)
async def update_chapter_outline(
    co_id: int, body: ChapterOutlineUpdate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    co = await db.get(ChapterOutline, co_id)
    if not co:
        raise HTTPException(404, "章纲不存在")
    async with get_write_session() as wdb:
        c = await wdb.get(ChapterOutline, co_id)
        data = body.model_dump(exclude_unset=True)
        for k, val in data.items():
            setattr(c, k, val)
        await wdb.flush()
        await wdb.refresh(c)
        return ChapterOutlineResp.model_validate(c)
