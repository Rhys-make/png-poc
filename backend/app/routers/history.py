from fastapi import APIRouter, UploadFile, File, Form, Header
from db_async import update_document_by_id_async, get_pool, get_history_async, save_history_async, get_document_full_by_id_async
from auth_utils import require_decorator, UserRole
from ai import sort_upload_file, run_workflow, update_dify_document_by_file
from datetime import datetime
from docx import Document
import PyPDF2
from io import BytesIO
import json
import os
import time
from utils import save_file_async, ensure_directory_async
from models import STAGE_NAMES, STATUS_NAMES, STATUS_COLORS, STATUS_ICONS
from db_async import get_pool, get_document_full_by_id_async, save_history_async, update_document_by_id_async

router = APIRouter(tags=["history"])


@router.get("/history/{document_id}")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def history(document_id: int, token: str = Header(None), current_user=None):
    """获取文档历史记录（需要用户权限）"""
    history_data = await get_history_async(document_id)
    return {"code": 200, "message": "获取历史记录成功", "data": history_data}

from fastapi.responses import FileResponse, JSONResponse

@router.get("/history/download/{history_id}")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def download_history_file(history_id: int, token: str = Header(None), current_user=None):
    """下载历史文件（需要用户权限）"""
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow("SELECT file_path, filename FROM history WHERE id = $1", history_id)
    
    if not row:
        return JSONResponse(status_code=404, content={"code": 2024, "message": "历史文件不存在"})
    file_path, filename = row
    return FileResponse(path=file_path, filename=filename, media_type='application/octet-stream')