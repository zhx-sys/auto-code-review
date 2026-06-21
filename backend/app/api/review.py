import asyncio
import os
import uuid
from fastapi import APIRouter, UploadFile, File, Form, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.config import STORAGE_DIR, MAX_FILE_SIZE, MAX_FILE_LINES, SUPPORTED_EXTENSIONS
from app.main import get_db, db_factory
from app.models import Task
from app.tasks import run_scan

router = APIRouter()


class ReviewRequest(BaseModel):
    code: str
    language: str | None = None
    filename: str | None = None


@router.post("/review")
async def submit_review(
    file: UploadFile | None = File(None),
    code: str | None = Form(None),
    language: str | None = Form(None),
    filename: str | None = Form(None),
    db: AsyncSession = Depends(get_db),
):
    content = None
    ext = None

    if file:
        if file.size and file.size > MAX_FILE_SIZE:
            raise HTTPException(400, f"文件超过 {MAX_FILE_SIZE // 1024 // 1024}MB 限制")
        content = (await file.read()).decode("utf-8", errors="replace")
        filename = file.filename or filename or "upload"
        _, ext = os.path.splitext(filename)
    elif code:
        content = code
        filename = filename or "inline"
        _, ext = os.path.splitext(filename) if filename else (None, "")

    if not content:
        raise HTTPException(400, "请上传文件或提供代码文本")

    lines = content.splitlines()
    if len(lines) > MAX_FILE_LINES:
        raise HTTPException(400, f"代码超过 {MAX_FILE_LINES} 行限制")

    detected_lang = SUPPORTED_EXTENSIONS.get(ext.lower()) if ext else None
    lang = language or detected_lang or "text"

    task_id = uuid.uuid4().hex[:12]
    source_path = os.path.join(STORAGE_DIR, "sources", f"{task_id}{ext or '.txt'}")

    with open(source_path, "w", encoding="utf-8") as f:
        f.write(content)

    task = Task(
        id=task_id,
        status="pending",
        language=lang,
        source_code_path=source_path,
    )
    db.add(task)
    await db.commit()

    # 触发后台扫描
    asyncio.create_task(run_scan(task_id, db_factory))

    return {
        "task_id": task_id,
        "status": "pending",
        "language": lang,
    }


@router.get("/review/{task_id}")
async def get_review_status(task_id: str, db: AsyncSession = Depends(get_db)):
    task = await db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "任务不存在")

    result = {
        "task_id": task.id,
        "status": task.status,
        "language": task.language,
        "created_at": task.created_at.isoformat() if task.created_at else None,
    }

    if task.status == "completed":
        result["score"] = task.score
        result["dimensions"] = task.dimensions
    elif task.status == "failed":
        result["error_message"] = task.error_message

    return result


@router.delete("/review/{task_id}")
async def delete_review(task_id: str, db: AsyncSession = Depends(get_db)):
    task = await db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "任务不存在")

    if task.source_code_path and os.path.exists(task.source_code_path):
        os.remove(task.source_code_path)
    if task.report and task.report.file_path and os.path.exists(task.report.file_path):
        os.remove(task.report.file_path)

    await db.delete(task)
    await db.commit()
    return {"deleted": task_id}
