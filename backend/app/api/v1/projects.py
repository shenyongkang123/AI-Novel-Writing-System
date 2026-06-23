"""项目路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import Project
from app.schemas.api import (
    ProjectBrief,
    ProjectCreate,
    ProjectResp,
    ProjectUpdate,
)

router = APIRouter()


@router.get("", response_model=list[ProjectBrief])
async def list_projects(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).order_by(Project.id.desc()))
    return result.scalars().all()


@router.post("", response_model=ProjectResp, status_code=201)
async def create_project(body: ProjectCreate, db: AsyncSession = Depends(get_db)):
    from app.core.database import get_write_session

    async with get_write_session() as wdb:
        project = Project(
            title=body.title,
            genre=body.genre,
            platform_target=body.platform_target,
            summary=body.summary,
        )
        wdb.add(project)
        await wdb.flush()
        await wdb.refresh(project)
        return ProjectResp.model_validate(project)


@router.get("/{project_id}", response_model=ProjectResp)
async def get_project(project_id: int, db: AsyncSession = Depends(get_db)):
    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    return project


@router.patch("/{project_id}", response_model=ProjectResp)
async def update_project(
    project_id: int, body: ProjectUpdate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    async with get_write_session() as wdb:
        p = await wdb.get(Project, project_id)
        data = body.model_dump(exclude_unset=True)
        for k, v in data.items():
            setattr(p, k, v)
        await wdb.flush()
        await wdb.refresh(p)
        return ProjectResp.model_validate(p)


@router.delete("/{project_id}", status_code=204)
async def delete_project(project_id: int, db: AsyncSession = Depends(get_db)):
    from app.core.database import get_write_session

    project = await db.get(Project, project_id)
    if not project:
        raise HTTPException(404, "项目不存在")
    async with get_write_session() as wdb:
        p = await wdb.get(Project, project_id)
        await wdb.delete(p)
    return None
