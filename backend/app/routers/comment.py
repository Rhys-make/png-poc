from fastapi import APIRouter, Body
from pydantic import BaseModel
import requests
import json      
from ai import comment_upload_file_async, comment_run_workflow_async
from fastapi import Form, Header, UploadFile, File
from io import BytesIO  
from db_async import get_document_by_id_async, save_comment_async, get_comment_suggestion_async, get_comments_by_document_id_async, save_comment_without_suggestion_async, update_comment_suggestion_async, get_comment_full_async
from auth_utils import require_decorator, UserRole
import os
import time 
import aiofiles

router = APIRouter(tags=["comments"])    

@router.post("/comments/{documents_id}")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def comment_file(
    documents_id: int,
    comment: str = Form(...),
    token: str = Header(None),
    current_user=None,
):
    """添加文档评论（需要用户权限）"""
    # 验证文档是否存在
    doc = await get_document_by_id_async(documents_id)
    if not doc:
        return {"code": 3000, "message": "未找到对应文档"}

    # 验证评论内容
    if not comment or not comment.strip():
        return {"code": 3001, "message": "评论内容不能为空"}

    # 保存评论到数据库（不包含suggestion）
    comment_id = await save_comment_without_suggestion_async(documents_id, current_user.username, comment.strip())
    if not comment_id:
        return {"code": 3002, "message": "保存评论失败"}
        
    return {
        "code": 200, 
        "message": "评论提交成功",
        "data": {
            "comment_id": comment_id,
            "document_id": documents_id,
            "comment": comment.strip(),
            "username": current_user.username
        }
    }

@router.get("/comments/suggestion/{comment_id}")  #根据comment_id获取suggestion  
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def get_suggestion(
    comment_id: int,
    token: str = Header(None),
    current_user=None,
):
    """获取评论建议（需要用户权限）"""
    # 获取评论完整信息
    comment_info = await get_comment_full_async(comment_id)
    if not comment_info:
        return {"code": 3003, "message": "评论不存在"}
    
    document_id, comment_username, comment_text, suggestion = comment_info
    
    # 如果suggestion不为空，直接返回
    if suggestion:
        try:
            # 尝试解析为JSON
            parsed_suggestion = json.loads(suggestion)
            return {"code": 200, "message": "获取评论建议成功", "data": parsed_suggestion}
        except json.JSONDecodeError:
            # 如果解析失败，返回原始字符串
            return {"code": 200, "message": "获取评论建议成功", "data": suggestion}
    
    # 如果suggestion为空，需要调用dify获取
    # 1. 获取文档信息
    doc = await get_document_by_id_async(document_id)
    if not doc:
        return {"code": 3004, "message": "关联文档不存在"}
    
    filename, file_path = doc
    
    # 2. 读取文件
    try:
        async with aiofiles.open(file_path, "rb") as f:
            file_content = await f.read()
        file_like = BytesIO(file_content)
        file_like.name = filename
    except Exception as e:
        print(f"读取文件失败: {str(e)}")
        return {"code": 3005, "message": "文件读取失败"}
    
    # 3. 上传到dify获取file_id
    file_id = await comment_upload_file_async(file_like, current_user.username)
    if not file_id:
        return {"code": 3006, "message": "上传至Dify平台失败"}
    
    # 4. 调用dify工作流获取suggestion
    resp = await comment_run_workflow_async(file_id, current_user.username, comment_text)
    
    if not resp:
        return {"code": 3007, "message": "Dify调用失败"}
    
    if resp.status_code != 200:
        return {"code": 3008, "message": "Dify调用失败", "detail": resp.text}
    
    dify_response = resp.json()
    answer_str = dify_response.get("answer", "")
    
    if not answer_str:
        return {"code": 3009, "message": "Dify返回空结果"}
    
    try:
        # 解析dify返回的结果
        json_array_str = f"[{answer_str}]"
        parsed_data = json.loads(json_array_str)
        
        # 格式化suggestion为字符串
        if isinstance(parsed_data, dict):
            suggestion_str = json.dumps(parsed_data, ensure_ascii=False)
        elif isinstance(parsed_data, list):
            suggestion_str = json.dumps(parsed_data, ensure_ascii=False)
        else:
            suggestion_str = str(parsed_data)
        
        # 5. 保存suggestion到数据库
        update_success = await update_comment_suggestion_async(comment_id, suggestion_str)
        if not update_success:
            print(f"警告: 更新suggestion失败，comment_id: {comment_id}")
        
        return {"code": 200, "message": "获取评论建议成功", "data": parsed_data}
        
    except json.JSONDecodeError:
        # 如果解析失败，直接保存和返回原始字符串
        await update_comment_suggestion_async(comment_id, answer_str)
        return {"code": 200, "message": "获取评论建议成功", "data": answer_str}

@router.get("/comments/{document_id}")  #根据document_id获取comments
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def list_comments(
    document_id: int,
    token: str = Header(None),
    current_user=None,
):
    """返回指定文档id下所有评论的id、comment、created_date（需要用户权限）"""
    comments = await get_comments_by_document_id_async(document_id)
    return {"code": 200, "message": "获取评论列表成功", "data": comments}



