"""快照路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import FactSnapshot
from app.schemas.api import FactSnapshotResp

router = APIRouter()


@router.get("/by-project/{project_id}", response_model=list[FactSnapshotResp])
async def list_snapshots(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FactSnapshot)
        .where(FactSnapshot.project_id == project_id)
        .order_by(FactSnapshot.snapshot_no)
    )
    return result.scalars().all()


@router.get("/latest/{project_id}", response_model=FactSnapshotResp)
async def get_latest_snapshot(project_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(FactSnapshot)
        .where(FactSnapshot.project_id == project_id)
        .order_by(FactSnapshot.snapshot_no.desc())
    )
    snap = result.scalars().first()
    if not snap:
        raise HTTPException(404, "尚无事实快照")
    return snap


@router.get("/{snapshot_id}", response_model=FactSnapshotResp)
async def get_snapshot(snapshot_id: int, db: AsyncSession = Depends(get_db)):
    snap = await db.get(FactSnapshot, snapshot_id)
    if not snap:
        raise HTTPException(404, "快照不存在")
    return snap
