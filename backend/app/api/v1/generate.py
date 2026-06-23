"""SSE 流式生成端点。

端点：
- POST /api/v1/projects/{project_id}/inspiration          M5 灵感变现
- POST /api/v1/projects/{project_id}/outline/generate      M6 大纲设计
- POST /api/v1/volumes/{volume_id}/expand                  M8 分卷扩写
- POST /api/v1/volumes/{volume_id}/chapter-outlines/generate  M10 章纲扩写
- POST /api/v1/chapters/{chapter_id}/generate              M12 章节扩写（含门禁+快照闭环）

阶段3/4 实现 pipeline 后填充。
"""
from fastapi import APIRouter

router = APIRouter()
