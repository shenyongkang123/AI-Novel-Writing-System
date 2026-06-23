"""API v1 路由聚合。"""
from fastapi import APIRouter

from app.api.v1 import (
    changes,
    chapters,
    generate,
    health,
    model_configs,
    outlines,
    projects,
    snapshots,
    volumes,
    workflow_runs,
)

api_router = APIRouter()
api_router.include_router(health.router, tags=["health"])
api_router.include_router(projects.router, prefix="/projects", tags=["projects"])
api_router.include_router(outlines.router, prefix="/outlines", tags=["outlines"])
api_router.include_router(volumes.router, prefix="/volumes", tags=["volumes"])
api_router.include_router(chapters.router, prefix="/chapters", tags=["chapters"])
api_router.include_router(generate.router, tags=["generate"])
api_router.include_router(snapshots.router, prefix="/snapshots", tags=["snapshots"])
api_router.include_router(changes.router, prefix="/changes", tags=["changes"])
api_router.include_router(model_configs.router, prefix="/model-configs", tags=["model-configs"])
api_router.include_router(workflow_runs.router, prefix="/workflow-runs", tags=["workflow-runs"])
