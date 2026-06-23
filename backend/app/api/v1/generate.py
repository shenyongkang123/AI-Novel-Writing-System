"""SSE 流式生成端点。

端点：
- POST /api/v1/projects/{project_id}/inspiration          M5 灵感变现
- POST /api/v1/projects/{project_id}/outline/generate      M6 大纲设计
- POST /api/v1/volumes/{volume_id}/expand                  M8 分卷扩写
- POST /api/v1/volumes/{volume_id}/chapter-outlines/generate  M10 章纲扩写
- POST /api/v1/chapters/{chapter_id}/generate              M12 章节扩写（含门禁+快照闭环）
- POST /api/v1/outlines/{outline_id}/volumes               创建卷
- POST /api/v1/chapter-outlines/{co_id}/chapter            据章纲创建章节
"""
from __future__ import annotations

from typing import AsyncIterator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.ai.nodes.chapter_node import run_chapter_generation
from app.ai.pipeline import (
    run_chapter_outline_expand,
    run_inspiration,
    run_outline,
    run_volume_expand,
)
from app.core.database import AsyncSessionLocal, get_write_session
from app.models import Chapter, ChapterOutline, Outline, Volume
from app.schemas.api import InspirationRequest

router = APIRouter()


def _sse_response(event_gen: AsyncIterator[str]) -> StreamingResponse:
    return StreamingResponse(
        event_gen,
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


# ===== M5 灵感变现 =====
@router.post("/projects/{project_id}/inspiration")
async def inspiration(project_id: int, body: InspirationRequest):
    if not body.seed.strip():
        raise HTTPException(400, "灵感片段不能为空")
    return _sse_response(run_inspiration(project_id, body.seed, body.genre))


# ===== M6 大纲设计 =====
@router.post("/projects/{project_id}/outline/generate")
async def outline_generate(project_id: int):
    return _sse_response(run_outline(project_id))


# ===== M8 分卷扩写 =====
@router.post("/volumes/{volume_id}/expand")
async def volume_expand(volume_id: int):
    return _sse_response(run_volume_expand(volume_id))


# ===== M10 章纲扩写 =====
@router.post("/volumes/{volume_id}/chapter-outlines/generate")
async def chapter_outlines_generate(volume_id: int, chapter_no: int = 1):
    return _sse_response(run_chapter_outline_expand(volume_id, chapter_no))


# ===== M12 章节扩写（闭环）=====
@router.post("/chapters/{chapter_id}/generate")
async def chapter_generate(chapter_id: int):
    return _sse_response(run_chapter_generation(chapter_id))


# ===== 辅助：创建卷/章节（生成前置）=====
@router.post("/outlines/{outline_id}/volumes", status_code=201)
async def create_volume_for_outline(outline_id: int, volume_no: int = 1, title: str = ""):
    async with AsyncSessionLocal() as db:
        outline = await db.get(Outline, outline_id)
        if not outline:
            raise HTTPException(404, "大纲不存在")
        project_id = outline.project_id
    async with get_write_session() as wdb:
        v = Volume(
            outline_id=outline_id,
            project_id=project_id,
            volume_no=volume_no,
            title=title or f"第{volume_no}卷",
        )
        wdb.add(v)
        await wdb.flush()
        await wdb.refresh(v)
        return {
            "id": v.id, "project_id": v.project_id, "outline_id": v.outline_id,
            "volume_no": v.volume_no, "title": v.title, "status": v.status,
        }


@router.post("/chapter-outlines/{co_id}/chapter", status_code=201)
async def create_chapter_for_outline(co_id: int):
    async with AsyncSessionLocal() as db:
        co = await db.get(ChapterOutline, co_id)
        if not co:
            raise HTTPException(404, "章纲不存在")
        volume_id = co.volume_id
        chapter_no = co.chapter_no
        title = co.title
    async with get_write_session() as wdb:
        ch = Chapter(
            volume_id=volume_id,
            chapter_outline_id=co_id,
            chapter_no=chapter_no,
            title=title,
            content="",
            status="草稿",
        )
        wdb.add(ch)
        await wdb.flush()
        await wdb.refresh(ch)
        return {
            "id": ch.id, "volume_id": ch.volume_id,
            "chapter_outline_id": ch.chapter_outline_id,
            "chapter_no": ch.chapter_no, "title": ch.title, "status": ch.status,
        }
