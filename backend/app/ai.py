import os
import httpx
import requests
import json
import asyncio
from io import BytesIO

DIFY_SORT_UPLOAD_URL = "https://chatwithdoc-api-dev.platform.ciandt.cn/v1/files/upload"
DIFY_SORT_WORKFLOW_URL = "https://chatwithdoc-api-dev.platform.ciandt.cn/v1/workflows/run"
DIFY_SORT_API_KEY = "app-iDqekwTGVqPPcOUhrqXeF86L"


DIFY_COMMENT_URL = "https://chatwithdoc-api-dev.platform.ciandt.cn/v1/chat-messages"
DIFY_COMMENT_API_KEY = "app-RW2WMnc7KQvPaFTLi9UeW162"

DIFY_KB_API_KEY = "dataset-uRmQOXiAU9rbyGQbgVfiUr96"
DIFY_KB_DATASET_ID = "f135f19e-b2c8-429b-8cf1-a1e1140e35ad"
DIFY_KB_BASE_URL = "https://chatwithdoc-api-dev.platform.ciandt.cn/v1/datasets"
# 异步版本函数
async def sort_upload_file_async(file, user):
    """异步上传文件到Dify"""
    headers = {
        "Authorization": f"Bearer {DIFY_SORT_API_KEY}",
    }
    files = {
        "file": (file.name, file, "application/octet-stream")
    }
    data = {
        "user": user
    }
    
    # 重试机制
    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"异步上传文件中... (尝试 {attempt + 1}/{max_retries})")
            async with httpx.AsyncClient(timeout=30.0, limits=httpx.Limits(max_connections=10)) as client:
                response = await client.post(DIFY_SORT_UPLOAD_URL, headers=headers, files=files, data=data)
                if response.status_code == 201:  # 201 表示创建成功
                    print("文件异步上传成功")
                    field_id = response.json().get("id")  # 获取上传的文件 ID
                    return field_id
                else:
                    print(f"文件异步上传失败，状态码: {response.status_code}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                        continue
                    return None
        except httpx.ConnectError as e:
            print(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return None
        except httpx.TimeoutException as e:
            print(f"超时错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return None
        except Exception as e:
            print(f"异步上传发生错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return None
    
    return None

async def run_workflow_async(file_id, user, response_mode="blocking"):
    """异步运行Dify工作流"""
    headers = {
        "Authorization": f"Bearer {DIFY_SORT_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "inputs": {
            "doc": [
                {
                    "transfer_method": "local_file",
                    "upload_file_id": file_id,
                    "type": "document"
                }
            ]
        },
        "response_mode": response_mode,
        "user": user
    }

    # 重试机制
    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"异步运行工作流... (尝试 {attempt + 1}/{max_retries})")
            print("workflow data:", json.dumps(data, ensure_ascii=False))
            async with httpx.AsyncClient(timeout=60.0, limits=httpx.Limits(max_connections=10)) as client:
                response = await client.post(DIFY_SORT_WORKFLOW_URL, headers=headers, json=data)
                print("workflow 异步返回:", response.text)
                if response.status_code == 200:
                    print("工作流异步执行成功")
                    return response.json()
                else:
                    print(f"工作流异步执行失败，状态码: {response.status_code}")
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                        continue
                    return {"status": "error", "message": f"Failed to execute workflow, status code: {response.status_code}"}
        except httpx.ConnectError as e:
            print(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"status": "error", "message": f"连接失败: {str(e)}"}
        except httpx.TimeoutException as e:
            print(f"超时错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"status": "error", "message": f"请求超时: {str(e)}"}
        except Exception as e:
            print(f"异步工作流发生错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"status": "error", "message": str(e)}
    
    return {"status": "error", "message": "所有重试都失败了"}

async def upload_to_dify_kb_async(file_path, filename):
    """异步上传到Dify知识库"""
    url = f"{DIFY_KB_BASE_URL}/{DIFY_KB_DATASET_ID}/document/create-by-file"
    headers = {
        "Authorization": f"Bearer {DIFY_KB_API_KEY}"
    }
    
    # 构造data参数 - 使用与同步版本相同的结构
    data_dict = {
        "indexing_technique": "high_quality",
        "process_rule": {
            "rules": {
                "pre_processing_rules": [
                    {"id": "remove_extra_spaces", "enabled": True},
                    {"id": "remove_urls_emails", "enabled": True}
                ],
                "segmentation": {
                    "separator": "###",
                    "max_tokens": 500
                }
            },
            "mode": "custom"
        }
    }
    
    try:
        print("异步上传到Dify知识库...")
        async with httpx.AsyncClient(timeout=30.0) as client:
            with open(file_path, "rb") as f:
                files = [
                    ('data', (None, json.dumps(data_dict), 'text/plain')),
                    ('file', (filename, f, 'application/octet-stream'))
                ]
                response = await client.post(url, headers=headers, files=files)
                print("知识库异步上传结果:", response.text)
                result = response.json()
                if "document" in result:
                    print("异步上传到Dify知识库成功")
                else:
                    print("异步上传到Dify知识库失败：", result)
                return result
    except Exception as e:
        print(f"异步知识库上传发生错误: {str(e)}")
        return {"error": str(e)}

# 保持原有的同步函数作为备用
def sort_upload_file(file, user):
    headers = {
        "Authorization": f"Bearer {DIFY_SORT_API_KEY}",
    }
    files = {
        "file": (file.name, file, "application/octet-stream")
    }
    data = {
        "user": user
    }
    
    try:
        print("上传文件中...")
        response = requests.post(DIFY_SORT_UPLOAD_URL, headers=headers, files=files, data=data)
        if response.status_code == 201:  # 201 表示创建成功
                print("文件上传成功")
                field_id=response.json().get("id")  # 获取上传的文件 ID
                return field_id
        else:
            print(f"文件上传失败，状态码: {response.status_code}")
            return None
            
           
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return None

def run_workflow(file_id, user, response_mode="blocking"):
    headers = {
        "Authorization": f"Bearer {DIFY_SORT_API_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "inputs": {
            "doc": [
                {
                    "transfer_method": "local_file",
                    "upload_file_id": file_id,
                    "type": "document"
                }
            ]
        },
        "response_mode": response_mode,
        "user": user
    }

    try:
        print("运行工作流...")
        print("workflow data:", json.dumps(data, ensure_ascii=False))
        response = requests.post(DIFY_SORT_WORKFLOW_URL, headers=headers, json=data)
        print("workflow 返回:", response.text)
        if response.status_code == 200:
            print("工作流执行成功")
            return response.json()
        else:
            print(f"工作流执行失败，状态码: {response.status_code}")
            return {"status": "error", "message": f"Failed to execute workflow, status code: {response.status_code}"}
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return {"status": "error", "message": str(e)}






async def comment_upload_file_async(file, user):
    """异步上传文件到Dify评论系统"""
    headers = {
        "Authorization": f"Bearer {DIFY_COMMENT_API_KEY}",
    }
    files = {
        "file": (file.name, file, "application/octet-stream")
    }
    data = {
        "user": user
    }
    
    try:
        print("异步上传文件中...")
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(DIFY_SORT_UPLOAD_URL, headers=headers, files=files, data=data)
            if response.status_code == 201:  # 201 表示创建成功
                print("异步文件上传成功")
                field_id = response.json().get("id")  # 获取上传的文件 ID
                return field_id
            else:
                print(f"异步文件上传失败，状态码: {response.status_code}")
                return None
    except Exception as e:
        print(f"异步上传发生错误: {str(e)}")
        return None

async def comment_run_workflow_async(file_id, username, comment):
    """异步调用Dify评论工作流"""
    payload = {
        "inputs": {
            "docx": {
                "type": "document",
                "transfer_method": "local_file",
                "upload_file_id": file_id
            }
        },
        "query": comment,
        "response_mode": "blocking",
        "user": username
    }
    headers = {
        "Authorization": f"Bearer {DIFY_COMMENT_API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        print("异步调用Dify评论工作流...")
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(DIFY_COMMENT_URL, json=payload, headers=headers)
            print("异步评论工作流调用完成")
            return response
    except Exception as e:
        print(f"异步评论工作流调用发生错误: {str(e)}")
        return None

def comment_upload_file(file, user):
    headers = {
        "Authorization": f"Bearer {DIFY_COMMENT_API_KEY}",
    }
    files = {
        "file": (file.name, file, "application/octet-stream")
    }
    data = {
        "user": user
    }
    
    try:
        print("上传文件中...")
        response = requests.post(DIFY_SORT_UPLOAD_URL, headers=headers, files=files, data=data)
        if response.status_code == 201:  # 201 表示创建成功
                print("文件上传成功")
                field_id=response.json().get("id")  # 获取上传的文件 ID
                return field_id
        else:
            print(f"文件上传失败，状态码: {response.status_code}")
            return None
            
           
    except Exception as e:
        print(f"发生错误: {str(e)}")
        return None

def comment_run_workflow(file_id, username, comment):
    payload = {
        "inputs": {
            "docx": {
                "type": "document",
                "transfer_method": "local_file",
                "upload_file_id": file_id
            }
        },
        "query": comment,
        "response_mode": "blocking",
        "user": username
    }
    headers = {
        "Authorization": f"Bearer {DIFY_COMMENT_API_KEY}",
        "Content-Type": "application/json"
    }
    response = requests.post(DIFY_COMMENT_URL, json=payload, headers=headers)
    return response








def update_dify_document_by_file(document_id, file_path, filename):
    url = f"{DIFY_KB_BASE_URL}/{DIFY_KB_DATASET_ID}/documents/{document_id}/update-by-file"
    headers = {
        "Authorization": f"Bearer {DIFY_KB_API_KEY}"
    }
    data_dict = {
        "indexing_technique": "high_quality",
        "process_rule": {
            "rules": {
                "pre_processing_rules": [
                    {"id": "remove_extra_spaces", "enabled": True},
                    {"id": "remove_urls_emails", "enabled": True}
                ],
                "segmentation": {
                    "separator": "###",
                    "max_tokens": 500
                }
            },
            "mode": "custom"
        }
    }
    files = [
        ('data', (None, json.dumps(data_dict), 'text/plain')),
        ('file', (filename, open(file_path, "rb"), 'application/octet-stream'))
    ]
    response = requests.post(url, headers=headers, files=files)
    return response.json()




DIFY_SEARCH_API_KEY = "app-ez5EbgEoa7YSgJ8G736j5zUH"
DIFY_SEARCH_BASE_URL = "https://chatwithdoc-api-dev.platform.ciandt.cn/v1"

async def dify_search_async(query, user):
    """异步搜索Dify知识库"""
    url = f"{DIFY_SEARCH_BASE_URL}/chat-messages"
    headers = {
        "Authorization": f"Bearer {DIFY_SEARCH_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "inputs": {
            "sys.query": query
        },
        "query": query,  # 这里必须加上
        "user": user,
        "response_mode": "blocking"
    }
    
    # 重试机制
    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"异步搜索Dify知识库... (尝试 {attempt + 1}/{max_retries})")
            async with httpx.AsyncClient(timeout=30.0, limits=httpx.Limits(max_connections=10)) as client:
                response = await client.post(url, headers=headers, json=data)
                print("异步搜索完成")
                if response.status_code == 200:
                    return response.json()
                else:
                    print(f"Dify搜索返回错误状态码: {response.status_code}")
                    return {"error": f"Dify API returned status code: {response.status_code}"}
        except httpx.ConnectError as e:
            print(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)  # 等待1秒后重试
                continue
            else:
                return {"error": f"连接失败: {str(e)}"}
        except httpx.TimeoutException as e:
            print(f"超时错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)  # 等待1秒后重试
                continue
            else:
                return {"error": f"请求超时: {str(e)}"}
        except Exception as e:
            print(f"异步搜索发生错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)  # 等待1秒后重试
                continue
            else:
                return {"error": str(e)}
    
    return {"error": "所有重试都失败了"}

def dify_search(query, user):
    url = f"{DIFY_SEARCH_BASE_URL}/chat-messages"
    headers = {
        "Authorization": f"Bearer {DIFY_SEARCH_API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "inputs": {
            "sys.query": query
        },
        "query": query,  # 这里必须加上
        "user": user,
        "response_mode": "blocking"
    }
    resp = requests.post(url, headers=headers, json=data)
    return resp.json()


async def delete_dify_document_async(document_id):
    """异步删除Dify知识库中的文档"""
    if not document_id:
        return {"error": "document_id is required"}
    
    url = f"{DIFY_KB_BASE_URL}/{DIFY_KB_DATASET_ID}/documents/{document_id}"
    headers = {
        "Authorization": f"Bearer {DIFY_KB_API_KEY}"
    }
    
    # 重试机制
    max_retries = 3
    for attempt in range(max_retries):
        try:
            print(f"异步删除Dify知识库文档... (尝试 {attempt + 1}/{max_retries})")
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.delete(url, headers=headers)
                print(f"删除知识库文档返回状态码: {response.status_code}")
                if response.status_code == 204:  # 删除成功通常返回204 No Content
                    print("异步删除Dify知识库文档成功")
                    return {"result": "success"}
                elif response.status_code == 404:
                    print("Dify知识库中的文档不存在")
                    return {"result": "not_found", "message": "Document not found in knowledge base"}
                else:
                    print(f"删除知识库文档失败，状态码: {response.status_code}")
                    result = response.json() if response.status_code != 204 else {"error": f"Status code: {response.status_code}"}
                    if attempt < max_retries - 1:
                        await asyncio.sleep(1)
                        continue
                    return {"error": f"Failed to delete document, status code: {response.status_code}", "details": result}
        except httpx.ConnectError as e:
            print(f"连接错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"error": f"连接失败: {str(e)}"}
        except httpx.TimeoutException as e:
            print(f"超时错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"error": f"请求超时: {str(e)}"}
        except Exception as e:
            print(f"异步删除知识库文档发生错误 (尝试 {attempt + 1}/{max_retries}): {str(e)}")
            if attempt < max_retries - 1:
                await asyncio.sleep(1)
                continue
            return {"error": str(e)}
    
    return {"error": "所有重试都失败了"}