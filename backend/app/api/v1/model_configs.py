"""模型配置路由。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_db
from app.models import ModelConfig, TASK_TYPES
from app.schemas.api import ModelConfigCreate, ModelConfigResp

router = APIRouter()


@router.get("", response_model=list[ModelConfigResp])
async def list_model_configs(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(ModelConfig).order_by(ModelConfig.task_type))
    return result.scalars().all()


@router.put("/{task_type}", response_model=ModelConfigResp)
async def upsert_model_config(
    task_type: str, body: ModelConfigCreate, db: AsyncSession = Depends(get_db)
):
    from app.core.database import get_write_session

    if task_type not in TASK_TYPES:
        raise HTTPException(400, f"非法 task_type，可选: {TASK_TYPES}")
    async with get_write_session() as wdb:
        result = await wdb.execute(
            select(ModelConfig).where(ModelConfig.task_type == task_type)
        )
        cfg = result.scalars().first()
        if not cfg:
            cfg = ModelConfig(task_type=task_type)
            wdb.add(cfg)
        if body.model_name is not None:
            cfg.model_name = body.model_name
        if body.api_base is not None:
            cfg.api_base = body.api_base
        if body.temperature is not None:
            cfg.temperature = body.temperature
        if body.max_tokens is not None:
            cfg.max_tokens = body.max_tokens
        cfg.enabled = body.enabled
        await wdb.flush()
        await wdb.refresh(cfg)
        return ModelConfigResp.model_validate(cfg)
