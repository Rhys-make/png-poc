from mmap import ACCESS_WRITE
from fastapi import APIRouter, UploadFile, File, Header, Form, Body, Request
from db_async import save_document_async, get_history_async, delete_document_by_id_async, get_document_by_name_async, select_documents_async, select_documents_fuzzy_async, check_filename_exists_async, check_filename_exists_except_async, update_document_classification_async, compare_document_comments_with_average_async
from auth_utils import require_user_decorator, require_decorator, UserRole, require_admin_decorator
from docx import Document
import PyPDF2
import io
from io import BytesIO
import json
import httpx
from ai import sort_upload_file_async, run_workflow_async, upload_to_dify_kb_async, dify_search_async, sort_upload_file, run_workflow, update_dify_document_by_file, delete_dify_document_async
import os
from datetime import datetime
import time
from fastapi.responses import JSONResponse, FileResponse
from typing import Optional
from fastapi import Query
from utils import save_file_async, ensure_directory_async
import asyncio
from models import STAGE_NAMES, STATUS_NAMES, STATUS_COLORS, STATUS_ICONS
from db_async import get_pool, get_document_full_by_id_async, save_history_async, update_document_by_id_async

router = APIRouter(tags=["documents"])

UPLOAD_DIR = "content"

# 文档访问密钥（固定常量，不允许通过网页修改）
CURRENT_ACCESS_KEY = "Zhengnan4568"

@router.post("/documents")#上传文件并分类，存入数据库同时上传到Dify知识库
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def upload_and_classify(
    file: UploadFile = File(...),
    custom_filename: str = Form(...),
    access: str = Form(...),
    token: str = Header(None),
    current_user=None
):
    """上传文档并分类（需要用户权限）"""
    # 直接使用装饰器注入的用户信息
    username = current_user.username
    if not file or not file.filename or not str(file.filename).strip():
        return {"code": 2001, "message": "上传文件不能为空"}

    # 验证自定义文件名
    if not custom_filename or not custom_filename.strip():
        return {"code": 2002, "message": "自定义文件名不能为空"}
    
    custom_filename = custom_filename.strip()


    if access not in ("Paid", "Free"):
        return {"code": 2003, "message": "access 只能为 Paid 或 Free"}
    
    # 检查自定义文件名是否已存在
    filename_exists = await check_filename_exists_async(custom_filename)
    if filename_exists:
        return {"code": 2004, "message": f"文件名 '{custom_filename}' 已存在，请使用其他文件名"}
    
    # 异步确保目录存在
    await ensure_directory_async(UPLOAD_DIR)
    
    # 获取原文件的扩展名，但使用自定义文件名
    _, original_ext = os.path.splitext(file.filename)
    # 如果自定义文件名没有扩展名，则添加原文件的扩展名
    if not os.path.splitext(custom_filename)[1] and original_ext:
        final_filename = f"{custom_filename}{original_ext}"
    else:
        final_filename = custom_filename
    
    # 再次检查加了扩展名后的文件名是否重复
    if final_filename != custom_filename:
        filename_exists_with_ext = await check_filename_exists_async(final_filename)
        if filename_exists_with_ext:
            return {"code": 2005, "message": f"文件名 '{final_filename}' 已存在，请使用其他文件名"}
    
    file_path = os.path.join(UPLOAD_DIR, final_filename)
    
    # 异步读取文件内容
    content = await file.read()
    
    # 异步保存文件到本地
    save_success = await save_file_async(file_path, content)
    if not save_success:
        return {"code": 2006, "message": "文件保存失败"}

    # 创建文件对象用于上传到Dify，使用自定义文件名
    file_like = BytesIO(content)
    file_like.name = final_filename  # 使用自定义文件名

    # 4. 异步上传到 Dify
    file_id = await sort_upload_file_async(file_like, username)
    if not file_id:
        return {"code": 2007, "message": "上传至 Dify 平台失败"}

    # 5. 异步分类请求
    result = await run_workflow_async(file_id, username)
    if result.get("status") == "error":
        return {"code": 2008, "message": "工作流执行失败", "details": result.get("message")}
    
    text = result["data"]["outputs"]["text"]
    text_clean = text.strip("`").replace("json", "").strip()
    data = json.loads(text_clean)
    classification = data["type"]
    print(classification)

    classification = classification.replace('\x00', '')

    # 6. 异步上传到 Dify 知识库，获取 dify_doc_id，使用自定义文件名
    kb_result = await upload_to_dify_kb_async(file_path, final_filename)
    if "document" not in kb_result:
        print("异步上传到Dify知识库失败：", kb_result)
        dify_doc_id = None
    else:
        dify_doc_id = kb_result["document"].get("id")

    # 7. 异步保存到数据库（包含 dify_doc_id），使用自定义文件名
    upload_time = datetime.now()
    save_success = await save_document_async(final_filename, file_path, classification, current_user.username, access, upload_time, dify_doc_id)
    if not save_success:
        return {"code": 2009, "message": "保存到数据库失败"}

    # 8. 返回结果
    return {
        "code": 200,
        "message": "分类成功,已同步至知识库",
        "data": {
            "filename": final_filename,  # 返回自定义文件名
            "classification": classification,
            "username": current_user.username,
            "access": access,
            "upload_time": upload_time.strftime("%Y-%m-%d %H:%M:%S")
        }
    }

@router.delete("/documents/{doc_id}")#删除接口
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def delete_document(doc_id: int, token: str = Header(None), current_user=None):

    
    # 1. 先获取文档的完整信息，包括dify_doc_id和file_path
    document = await get_document_full_by_id_async(doc_id)
    if not document:
        return {"code": 2010, "message": "文档不存在"}
    
    # 假设字段顺序为 (id, filename, file_path, classification, username, access, upload_time, dify_doc_id)
    dify_doc_id = document[7] if len(document) > 7 else None
    file_path = document[2] if len(document) > 2 else None
    
    # 2. 如果存在dify_doc_id，先删除Dify知识库中的文档
    if dify_doc_id:
        print(f"删除知识库文档，dify_doc_id: {dify_doc_id}")
        kb_delete_result = await delete_dify_document_async(dify_doc_id)
        if "error" in kb_delete_result:
            print(f"删除知识库文档失败: {kb_delete_result}")
            # 注意：这里我们继续删除数据库记录，即使知识库删除失败
            # 您可以根据业务需求决定是否要阻止删除
        else:
            print("知识库文档删除成功")
    else:
        print("文档没有对应的知识库ID，跳过知识库删除")
    
    # 3. 删除本地文件
    if file_path and os.path.exists(file_path):
        try:
            os.remove(file_path)
            print(f"本地文件删除成功: {file_path}")
        except Exception as e:
            print(f"删除本地文件失败: {str(e)}")
            # 继续删除数据库记录
    
    # 4. 删除数据库记录
    deleted = await delete_document_by_id_async(doc_id)
    if not deleted:
        return {"code": 2011, "message": "删除数据库记录失败"}
    
    return {"code": 200, "message": "文档删除成功（包括知识库和本地文件）"}

@router.get("/documents")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def select_documents_api(
    # 模糊搜索参数（主要搜索字段）
    filename: Optional[str] = Query(None, description="文件名关键字搜索"),
    classification: Optional[str] = Query(None, description="分类关键字搜索"),
    username: Optional[str] = Query(None, description="用户名关键字搜索"),
    # 精确匹配参数（枚举值字段）
    access: Optional[str] = Query(None, description="访问级别 (Paid/Free)"),
    status: Optional[str] = Query(None, description="状态"),
    # 暂不处理的参数
    upload_time: Optional[str] = Query(None, description="上传时间（暂不支持）"),
    token: str = Header(None),
    current_user=None
):

    # 构建精确匹配过滤器（仅用于枚举值字段）
    exact_filters = {}
    if access:
        exact_filters["access"] = access
    if status:
        exact_filters["stagename"] = status
    
    # 构建模糊搜索过滤器（主要搜索字段）
    fuzzy_filters = {}
    if filename:
        fuzzy_filters["filename"] = filename
    if classification:
        fuzzy_filters["classification"] = classification
    if username:
        fuzzy_filters["username"] = username
    
    # 处理日期查询
    date_filters = {}
    if upload_time:
        try:
            # 验证日期格式
            from datetime import datetime
            parsed_date = datetime.strptime(upload_time, "%Y-%m-%d")
            date_filters["upload_time"] = upload_time
        except ValueError:
            return {"code": 400, "message": "日期格式错误，请使用 YYYY-MM-DD 格式"}

    print(f"精确匹配过滤器: {exact_filters}")  # 添加调试日志
    print(f"模糊搜索过滤器: {fuzzy_filters}")  # 添加调试日志
    

    results = await select_documents_fuzzy_async(exact_filters, fuzzy_filters)
    
    print(f"查询结果数量: {len(results)}")  # 添加调试日志
 
    docs = [
        {
            "id": row[0],
            "filename": row[1],
            "classification": row[2],
            "username": row[3],
            "access": row[4],
            "upload_time": row[5].strftime("%Y-%m-%d %H:%M:%S") if hasattr(row[5], "strftime") else str(row[5]),
            "stagenames": row[6],
            "status": row[7]
        }
        for row in results
    ]
    return {"code": 200, "data": docs}

@router.post("/search_documents")#搜索接口
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def search_documents(
    query: str = Body(...),
    token: str = Header(None),
    current_user=None
):

    # 异步搜索Dify知识库
    dify_result = await dify_search_async(query, current_user.username)
    
    # 检查搜索是否成功
    if "error" in dify_result:
        return {"code": 2012, "message": "搜索失败", "details": dify_result["error"]}
    
    # 解析 Dify 返回的相关文档
    retriever_resources = dify_result.get("metadata", {}).get("retriever_resources", [])
    matched_files = []
    seen_filenames = set()
    
    for resource in retriever_resources:
        doc_name = resource.get("document_name")
        if doc_name in seen_filenames:
            continue  # 跳过重复
        seen_filenames.add(doc_name)
        doc = await get_document_by_name_async(doc_name)
        if doc:
            matched_files.append({
                "id": doc[0],
                "filename": doc[1],
                "classification": doc[2],
                "username": doc[3],
                "access": doc[4],
                "upload_time": doc[5] if doc[5] else None,
                "file_path": doc[6]
            })
    
    return {"code": 200, "data": matched_files}

@router.get("/documents/download")#下载接口
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def download_file(filename: str, token: str = Header(None), current_user=None):


    # 假设所有文件都在 content 目录下
    file_path = os.path.join(os.path.dirname(__file__), "../content", filename)
    if not os.path.exists(file_path):
        # 下载失败，返回JSON错误信息
        return JSONResponse(status_code=404, content={"code": 2013, "message": "下载失败，文件不存在"})
    # 下载成功，添加自定义header
    response = FileResponse(
        path=file_path,
        filename=filename,  # 下载时显示的文件名
        media_type='application/octet-stream'
    )
    response.headers["X-Download-Status"] = "success"
    response.headers["X-Download-Message"] = "download succes"
    return response



UPLOAD_DIR = "content"

@router.put("/documents/{doc_id}")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def update_document(
    doc_id: int,
    file: UploadFile = File(...),
    custom_filename: str = Form(...),
    access: str = Form(...),
    token: str = Header(None),
    current_user=None
):
    """更新文档（需要用户权限）"""
    # 直接使用装饰器注入的用户信息
    username = current_user.username
    if not file or not file.filename or not str(file.filename).strip():
        return {"code": 2001, "message": "上传文件不能为空"}
    
    # 验证自定义文件名
    if not custom_filename or not custom_filename.strip():
        return {"code": 2002, "message": "自定义文件名不能为空"}
    
    custom_filename = custom_filename.strip()
    
    if access not in ("Paid", "Free"):
        return {"code": 2003, "message": "access 只能为 Paid 或 Free"}
    
    # 检查自定义文件名是否已存在（排除当前文档）
    filename_exists = await check_filename_exists_except_async(custom_filename, doc_id)
    if filename_exists:
        return {"code": 2004, "message": f"文件名 '{custom_filename}' 已存在，请使用其他文件名"}
    
    # 获取原文件的扩展名，但使用自定义文件名
    _, original_ext = os.path.splitext(file.filename)
    # 如果自定义文件名没有扩展名，则添加原文件的扩展名
    if not os.path.splitext(custom_filename)[1] and original_ext:
        final_filename = f"{custom_filename}{original_ext}"
    else:
        final_filename = custom_filename
    
    # 再次检查加了扩展名后的文件名是否重复（排除当前文档）
    if final_filename != custom_filename:
        filename_exists_with_ext = await check_filename_exists_except_async(final_filename, doc_id)
        if filename_exists_with_ext:
            return {"code": 2005, "message": f"文件名 '{final_filename}' 已存在，请使用其他文件名"}

    # 1. 在更新前保存历史版本
    current_doc = await get_document_full_by_id_async(doc_id)
    if current_doc:
        # 假设字段顺序为 (id, filename, file_path, classification, username, access, upload_time, dify_doc_id)
        document_info = {
            'id': current_doc[0],
            'filename': current_doc[1],
            'file_path': current_doc[2],
            'classification': current_doc[3],
            'username': current_doc[4],
            'access': current_doc[5],
            'upload_time': current_doc[6]
        }
        save_success = await save_history_async(document_info)
        if not save_success:
            return {"code": 2025, "message": "保存历史版本失败"}
        dify_doc_id = current_doc[7] if len(current_doc) > 7 else None
    else:
        dify_doc_id = None

    # 2. 异步保存新文件到本地，使用自定义文件名
    await ensure_directory_async(UPLOAD_DIR)
    file_path = os.path.join(UPLOAD_DIR, final_filename)
    
    content = await file.read()
    save_success = await save_file_async(file_path, content)
    if not save_success:
        return {"code": 2026, "message": "文件保存失败"}

    # 3. 覆盖 Dify 知识库中的原文件，使用自定义文件名
    if dify_doc_id:
        dify_update_result = update_dify_document_by_file(dify_doc_id, file_path, final_filename)
        print("Dify update result:", dify_update_result)
        if not dify_update_result.get("document"):
            return {"code": 2027, "message": "Dify知识库更新失败", "details": dify_update_result}

    # 4. 分类、其它业务逻辑（如 run_workflow）
    # 创建文件对象用于上传到Dify，使用自定义文件名
    file_like = BytesIO(content)
    file_like.name = final_filename

    # 4. 上传到 Dify（使用你的封装函数）
    file_id = sort_upload_file(file_like, username)
    if not file_id:
        return {"code": 2028, "message": "上传至 Dify 平台失败"}

    # 5. 分类请求（使用你的封装函数）
    result = run_workflow(file_id, username)
    if result.get("status") == "error":
        return {"code": 2029, "message": "工作流执行失败", "details": result.get("message")}
    
    text = result["data"]["outputs"]["text"]
    text_clean = text.strip("`").replace("json", "").strip()
    data = json.loads(text_clean)
    classification = data["type"]
    value = data["type"]
    print(value)

    upload_time = datetime.now()

    # 5. 异步更新本地数据库，使用自定义文件名
    updated = await update_document_by_id_async(
        doc_id,
        final_filename,  # 使用自定义文件名
        file_path,
        value,         # classification
        username,
        access,
        upload_time,
        dify_doc_id
    )
    if not updated:
        return {"code": 2030, "message": "未找到对应文档"}
    return {
        "code": 200, 
        "message": "修改成功",
        "data": {
            "filename": final_filename,  # 返回自定义文件名
            "classification": value,
            "username": current_user.username,
            "access": access,
            "upload_time": upload_time.strftime("%Y-%m-%d %H:%M:%S")
        }
    }



@router.get("/documents/{document_id}/process-status")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def get_document_process_status(document_id: int, token: str = Header(None), current_user=None):
    """获取单个文档的流程状态"""

    
    pool = await get_pool()
    async with pool.acquire() as conn:
        # 获取文档信息
        document = await conn.fetchrow("""
            SELECT id, filename, stagename, status, classification, username, access, upload_time
            FROM documents 
            WHERE id = $1
        """, document_id)
    
    if not document:
        return {"code": 2014, "message": "Document not found"}
    
    # 构建所有阶段的状态
    all_stages = []
    current_stage_id = document[2]  # stagename
    current_status = document[3]    # status
    
    # 定义阶段顺序
    stage_order = ["review", "public_comment", "ballot_approval", "final_publication"]
    current_stage_index = stage_order.index(current_stage_id) if current_stage_id in stage_order else 0
    
    for i, stage_id in enumerate(stage_order):
        stage_status = 0  # 默认未开始
        
        if i < current_stage_index:
            # 当前阶段之前的阶段都应该是已完成
            stage_status = 2
        elif i == current_stage_index:
            # 当前阶段使用数据库中的状态
            stage_status = current_status
        else:
            # 当前阶段之后的阶段都是未开始
            stage_status = 0
        
        all_stages.append({
            "id": stage_id,
            "name": STAGE_NAMES.get(stage_id, stage_id),
            "status": stage_status,
            "status_name": STATUS_NAMES.get(stage_status, "Unknown"),
            "color": STATUS_COLORS.get(stage_status, "grey"),
            "icon": STATUS_ICONS.get(stage_status, "circle"),
            "is_current": stage_id == current_stage_id
        })
    
    return {
        "code": 200,
        "message": "获取文档流程状态成功",
        "data": {
            "document": {
                "id": document[0],
                "filename": document[1],
                "classification": document[4],
                "username": document[5],
                "access": document[6],
                "upload_time": document[7].strftime("%Y-%m-%d %H:%M:%S") if document[7] else None
            },
            "process_name": "Standards Adoption Process (≤6 months)",
            "current_stage": STAGE_NAMES.get(current_stage_id, current_stage_id),
            "current_status": STATUS_NAMES.get(current_status, "Unknown"),
            "total_stages": len(all_stages),
            "completed_stages": sum(1 for stage in all_stages if stage["status"] == 2),
            "stages": all_stages
        }
    }

@router.put("/documents/{document_id}/process-status")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def update_document_process_status(
    document_id: int,
    stagename: str = Form(...),
    status: str = Form(...),
    token: str = Header(None),
    current_user=None
):
    """更新单个文档的流程状态"""

    
    if stagename not in STAGE_NAMES:
        return {"code": 2015, "message": "Invalid stage name"}
    
    # 确保status是整数
    try:
        status_int = int(status)
    except ValueError:
        return {"code": 2016, "message": "Status value must be 0, 1 or 2"}
    
    if status_int not in [0, 1, 2]:
        return {"code": 2016, "message": "Status value must be 0, 1 or 2"}
    
    # 定义阶段顺序
    stage_order = ["review", "public_comment", "ballot_approval", "final_publication"]
    
    # 验证阶段顺序逻辑
    if stagename not in stage_order:
        return {"code": 2031, "message": "Invalid stage name in workflow"}
    
    pool = await get_pool()
    async with pool.acquire() as conn:
        # 检查文档是否存在并获取当前状态
        document = await conn.fetchrow("SELECT filename, stagename, status FROM documents WHERE id = $1", document_id)
        if not document:
            return {"code": 2014, "message": "Document not found"}
        
        current_stagename = document[1]
        current_status = document[2]
        current_stage_index = stage_order.index(current_stagename) if current_stagename in stage_order else 0
        new_stage_index = stage_order.index(stagename)
        
        # 验证状态变更的合理性
        if new_stage_index < current_stage_index:
            # 不能跳回到之前的阶段
            return {"code": 2018, "message": "Cannot go back to previous stage"}
        
        if new_stage_index > current_stage_index + 1:
            # 不能跳过阶段
            return {"code": 2019, "message": "Cannot skip stages, must proceed in order"}
        
        if new_stage_index == current_stage_index and status_int < current_status:
            # 不能降低当前阶段的状态
            return {"code": 2020, "message": "Cannot lower the status of the current stage"}
        
        # 更新文档的阶段和状态
        await conn.execute("""
            UPDATE documents 
            SET stagename = $1, status = $2 
            WHERE id = $3
        """, stagename, status_int, document_id)
    
    return {
        "code": 200,
        "message": "文档流程状态更新成功",
        "data": {
            "document_id": document_id,
            "stagename": stagename,
            "status": status_int
        }
    }

@router.patch("/documents/{doc_id}/classification")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def update_document_classification(
    doc_id: int,
    classification: str = Form(...),
    token: str = Header(None),
    current_user=None
):
    """修改文档分类"""

    
    # 验证classification输入
    if not classification or not classification.strip():
        return {"code": 2021, "message": "分类不能为空"}
    
    classification = classification.strip()
    
    # 检查文档是否存在
    document = await get_document_full_by_id_async(doc_id)
    if not document:
        return {"code": 2022, "message": "文档不存在"}
    
    # 获取文档信息
    # 假设字段顺序为 (id, filename, file_path, classification, username, access, upload_time, dify_doc_id)
    old_classification = document[3]
    document_filename = document[1]
    document_username = document[4]
    
    # 检查是否有权限修改（可选：只允许文档所有者修改）
    # if document_username != username:
    #     return {"code": 403, "message": "无权限修改此文档"}
    
    # 如果分类没有变化，直接返回成功
    if old_classification == classification:
        return {
            "code": 200,
            "message": "分类修改成功",
            "data": {
                "document_id": doc_id,
                "filename": document_filename,
                "old_classification": old_classification,
                "new_classification": classification,
                "message": "分类未发生变化"
            }
        }
    
    # 更新分类
    success = await update_document_classification_async(doc_id, classification)
    if not success:
        return {"code": 2023, "message": "更新分类失败"}
    
    return {
        "code": 200,
        "message": "分类修改成功",
        "data": {
            "document_id": doc_id,
            "filename": document_filename,
            "old_classification": old_classification,
            "new_classification": classification
        }
    }

@router.get("/documents/{document_id}/comment-comparison")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def compare_document_comments(document_id: int, token: str = Header(None), current_user=None):
    """检查文档评论数与平均值的比较，返回0（小于平均值）或1（大于等于平均值）"""
    
    # 比较文档评论数与平均值
    result = await compare_document_comments_with_average_async(document_id)
    
    return {
        "code": 200,
        "message": "获取评论比较结果成功",
        "data": {
            "document_id": document_id,
            "comparison_result": result  # 0 表示小于平均值，1 表示大于等于平均值
     
        }
    }

@router.post("/documents/verify-access")
@require_decorator([UserRole.USER, UserRole.ADMIN])
async def verify_document_access(
    access: str = Form(...),
    secret_key: str = Form(None),
    token: str = Header(None),
    current_user=None
):
    """验证文档访问权限
    
    Args:
        access: 访问权限类型，"paid" 或 "free"
        secret_key: 密钥，仅在 access="paid" 时需要
        token: 用户认证令牌
        current_user: 当前用户信息
    
    Returns:
        成功: {"code": 10000, "message": "访问权限验证成功"}
        失败: {"code": 10001, "message": "Key validation failed."}
    """
    
    # 验证 access 参数
    if access not in ["paid", "free"]:
        return {"code": 10002, "message": "access 参数只能是 'paid' 或 'free'"}
    
    # 如果是免费访问，直接返回成功
    if access == "free":
        return {
            "code": 10000,
            "message": "访问权限验证成功",
            "data": {
                "access": "free",
                "verified": True
            }
        }
    
    # 如果是付费访问，需要验证密钥
    if access == "paid":
        # 检查是否提供了密钥
        if not secret_key or not secret_key.strip():
            return {"code": 10003, "message": "付费访问需要提供密钥"}
        
        # 验证密钥是否正确
        if secret_key.strip() == CURRENT_ACCESS_KEY:
            return {
                "code": 10000,
                "message": "访问权限验证成功",
                "data": {
                    "access": "paid",
                    "verified": True
                }
            }
        else:
            return {
                "code": 10001,
                "message": "Key validation failed.",
                "data": {
                    "access": "paid",
                    "verified": False
                }
            }

# 