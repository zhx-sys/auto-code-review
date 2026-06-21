import os
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.main import get_db
from app.models import Task, Report

router = APIRouter()


@router.get("/reports")
async def list_reports(
    language: str | None = Query(None),
    date_from: str | None = Query(None),
    date_to: str | None = Query(None),
    min_score: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    stmt = select(Task).where(Task.status == "completed")

    if language:
        stmt = stmt.where(Task.language == language)
    if date_from:
        stmt = stmt.where(Task.created_at >= date_from)
    if date_to:
        stmt = stmt.where(Task.created_at <= date_to)
    if min_score is not None:
        stmt = stmt.where(Task.score >= min_score)

    stmt = stmt.order_by(Task.created_at.desc())

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar()

    offset = (page - 1) * page_size
    stmt = stmt.offset(offset).limit(page_size)
    rows = (await db.execute(stmt)).scalars().all()

    items = []
    for task in rows:
        items.append({
            "task_id": task.id,
            "language": task.language,
            "score": task.score,
            "source_code_path": task.source_code_path,
            "created_at": task.created_at.isoformat() if task.created_at else None,
        })

    return {
        "total": total,
        "page": page,
        "page_size": page_size,
        "items": items,
    }


@router.get("/reports/{task_id}")
async def download_report(
    task_id: str,
    format: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    task = await db.get(Task, task_id)
    if not task or not task.report:
        raise HTTPException(404, "报告不存在")

    report = task.report
    file_path = report.file_path

    if not file_path or not os.path.exists(file_path):
        raise HTTPException(404, "报告文件不存在")

    if format == "json":
        return {
            "task_id": task.id,
            "score": task.score,
            "dimensions": task.dimensions,
            "language": task.language,
        }

    return FileResponse(file_path, media_type="text/markdown", filename=f"review-{task_id}.md")
