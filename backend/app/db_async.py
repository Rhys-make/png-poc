# db_async.py - 异步数据库操作模块
import asyncpg
import json
import os
import shutil
import time
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any

# 数据库配置
db_config = {
    "database": "register",
    "user": "postgres",
    "password": "Zhengnan4568",
    "host": "localhost",
    "port": 5432
}

# 全局连接池
_pool = None

async def get_pool():
    """获取数据库连接池"""
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(**db_config)
    return _pool

async def close_pool():
    """关闭数据库连接池"""
    global _pool
    if _pool:
        await _pool.close()
        _pool = None

# 用户相关操作
async def get_user_by_username_async(username: str) -> Optional[tuple]:
    """异步根据用户名获取用户"""
    pool = await get_pool()
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            "SELECT id, username, password, role FROM users WHERE username = $1",
            username
        )
        return row

async def add_user_async(username: str, password: str, role: str = "user") -> bool:
    """异步创建用户"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO users (username, password, role) VALUES ($1, $2, $3)",
                username, password, role
            )
        return True
    except Exception as e:
        print(f"异步创建用户失败: {str(e)}")
        return False

# Token相关操作已经移除 - 现在使用JWT装饰器系统
# 文档相关操作
async def save_document_async(filename: str, file_path: str, classification: str, 
                             username: str, access: str, upload_time: datetime, 
                             dify_doc_id: str, stagename: str = "draft_proposal", 
                             status: int = 0) -> bool:
    """异步保存文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO documents 
                   (filename, file_path, classification, username, access, upload_time, dify_doc_id, stagename, status) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)""",
                filename, file_path, classification, username, access, upload_time, 
                dify_doc_id, stagename, status
            )
        return True
    except Exception as e:
        print(f"异步保存文档失败: {str(e)}")
        return False

async def select_documents_async(filters: dict) -> List[tuple]:
    """异步查询文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            base_sql = "SELECT id, filename, classification, username, access, upload_time, stagename, status FROM documents WHERE 1=1"
            params = []
            param_count = 1
            
            for key, value in filters.items():
                base_sql += f" AND {key} = ${param_count}"
                params.append(value)
                param_count += 1
            
            base_sql += " ORDER BY upload_time DESC"
            rows = await conn.fetch(base_sql, *params)
            return [tuple(row) for row in rows]
    except Exception as e:
        print(f"异步查询文档失败: {str(e)}")
        return []

async def select_documents_fuzzy_async(filters: dict, fuzzy_filters: dict = None, date_filter: str = None) -> List[tuple]:
    """异步查询文档，支持模糊搜索和日期筛选"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            base_sql = "SELECT id, filename, classification, username, access, upload_time, stagename, status FROM documents WHERE 1=1"
            params = []
            param_count = 1
            
            # 处理精确匹配的过滤器
            for key, value in filters.items():
                base_sql += f" AND {key} = ${param_count}"
                params.append(value)
                param_count += 1
            
            # 处理模糊搜索的过滤器
            if fuzzy_filters:
                for key, value in fuzzy_filters.items():
                    if value:  # 只有当值不为空时才添加模糊搜索条件
                        base_sql += f" AND {key} ILIKE ${param_count}"
                        params.append(f"%{value}%")  # 添加通配符进行模糊匹配
                        param_count += 1
            
            # 处理日期筛选（精确匹配年月日）
            if date_filter:
                base_sql += f" AND DATE(upload_time) = TO_DATE(${param_count}, 'YYYY-MM-DD')"
                params.append(date_filter)
                param_count += 1
            
            base_sql += " ORDER BY upload_time DESC"
            print(f"执行SQL: {base_sql}")  # 调试日志
            print(f"参数: {params}")  # 调试日志
            rows = await conn.fetch(base_sql, *params)
            return [tuple(row) for row in rows]
    except Exception as e:
        print(f"异步模糊查询文档失败: {str(e)}")
        return []

async def delete_document_by_id_async(doc_id: int) -> bool:
    """异步删除文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM documents WHERE id = $1",
                doc_id
            )
            return result != "DELETE 0"
    except Exception as e:
        print(f"异步删除文档失败: {str(e)}")
        return False

async def update_document_by_id_async(doc_id: int, filename: str, file_path: str, 
                                     classification: str, username: str, access: str, 
                                     upload_time: datetime, dify_doc_id: str) -> bool:
    """异步更新文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """UPDATE documents 
                   SET filename = $1, file_path = $2, classification = $3, username = $4, 
                       access = $5, upload_time = $6, dify_doc_id = $7 
                   WHERE id = $8""",
                filename, file_path, classification, username, access, upload_time, 
                dify_doc_id, doc_id
            )
        return True
    except Exception as e:
        print(f"异步更新文档失败: {str(e)}")
        return False

async def get_document_by_id_async(doc_id: int) -> Optional[tuple]:
    """异步根据ID获取文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT filename, file_path FROM documents WHERE id = $1",
                doc_id
            )
            return row
    except Exception as e:
        print(f"异步获取文档失败: {str(e)}")
        return None

async def get_document_full_by_id_async(doc_id: int) -> Optional[tuple]:
    """异步根据ID获取文档完整信息"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id, filename, file_path, classification, username, access, upload_time, dify_doc_id FROM documents WHERE id = $1",
                doc_id
            )
            return row
    except Exception as e:
        print(f"异步获取文档完整信息失败: {str(e)}")
        return None

async def get_document_by_name_async(doc_name: str) -> Optional[tuple]:
    """异步根据文件名获取文档"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id, filename, classification, username, access, upload_time, file_path FROM documents WHERE filename = $1",
                doc_name
            )
            return row
    except Exception as e:
        print(f"异步根据文件名获取文档失败: {str(e)}")
        return None

async def check_filename_exists_async(filename: str) -> bool:
    """异步检查文件名是否已存在"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id FROM documents WHERE filename = $1",
                filename
            )
            return row is not None
    except Exception as e:
        print(f"异步检查文件名失败: {str(e)}")
        return False

async def check_filename_exists_except_async(filename: str, exclude_doc_id: int) -> bool:
    """异步检查文件名是否已存在（排除指定文档ID）"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id FROM documents WHERE filename = $1 AND id != $2",
                filename, exclude_doc_id
            )
            return row is not None
    except Exception as e:
        print(f"异步检查文件名失败: {str(e)}")
        return False

async def update_document_classification_async(doc_id: int, classification: str) -> bool:
    """异步更新文档的分类"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "UPDATE documents SET classification = $1 WHERE id = $2",
                classification, doc_id
            )
            return result != "UPDATE 0"
    except Exception as e:
        print(f"异步更新文档分类失败: {str(e)}")
        return False

# 管理员功能相关操作

async def get_all_users_async(username_filter: str = None) -> List[tuple]:
    """异步获取所有用户，支持username模糊搜索，保持原始顺序（按ID排序）"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            if username_filter:
                # 模糊搜索username
                rows = await conn.fetch(
                    "SELECT id, username, password, role FROM users WHERE username ILIKE $1 ORDER BY id",
                    f"%{username_filter}%"
                )
            else:
                # 获取所有用户
                rows = await conn.fetch(
                    "SELECT id, username, password, role FROM users ORDER BY id"
                )
            return [tuple(row) for row in rows]
    except Exception as e:
        print(f"异步获取用户列表失败: {str(e)}")
        return []

async def get_user_by_id_async(user_id: int) -> Optional[tuple]:
    """异步根据ID获取用户"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id, username, password, role FROM users WHERE id = $1",
                user_id
            )
            return row
    except Exception as e:
        print(f"异步获取用户失败: {str(e)}")
        return None

async def update_user_async(user_id: int, username: str, password: str, role: str = None) -> bool:
    """异步更新用户信息"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            if role is not None:
                result = await conn.execute(
                    "UPDATE users SET username = $1, password = $2, role = $3 WHERE id = $4",
                    username, password, role, user_id
                )
            else:
                result = await conn.execute(
                    "UPDATE users SET username = $1, password = $2 WHERE id = $3",
                    username, password, user_id
                )
            return result != "UPDATE 0"
    except Exception as e:
        print(f"异步更新用户失败: {str(e)}")
        return False

async def delete_user_async(user_id: int) -> bool:
    """异步删除用户"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            result = await conn.execute(
                "DELETE FROM users WHERE id = $1",
                user_id
            )
            return result != "DELETE 0"
    except Exception as e:
        print(f"异步删除用户失败: {str(e)}")
        return False

async def check_username_exists_async(username: str, exclude_user_id: int = None) -> bool:
    """异步检查用户名是否已存在"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            if exclude_user_id:
                row = await conn.fetchrow(
                    "SELECT id FROM users WHERE username = $1 AND id != $2",
                    username, exclude_user_id
                )
            else:
                row = await conn.fetchrow(
                    "SELECT id FROM users WHERE username = $1",
                    username
                )
            return row is not None
    except Exception as e:
        print(f"异步检查用户名失败: {str(e)}")
        return False

# 评论相关操作
async def save_comment_async(document_id: int, username: str, comment: str, suggestion: str) -> bool:
    """异步保存评论"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "INSERT INTO comments (document_id, username, comment, suggestion, created_date) VALUES ($1, $2, $3, $4, $5)",
                document_id, username, comment, suggestion, datetime.now().date()
            )
        return True
    except Exception as e:
        print(f"异步保存评论失败: {str(e)}")
        return False

async def get_comment_suggestion_async(comment_id: int) -> str:
    """异步获取评论建议"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT suggestion FROM comments WHERE id = $1",
                comment_id
            )
            return row[0] if row else ""
    except Exception as e:
        print(f"异步获取评论建议失败: {str(e)}")
        return ""

async def get_comments_by_document_id_async(document_id: int) -> List[Dict[str, Any]]:
    """异步获取文档的所有评论"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, comment, created_date FROM comments WHERE document_id = $1 ORDER BY created_date DESC",
                document_id
            )
            return [
                {
                    "id": row[0], 
                    "comment": row[1], 
                    "created_date": row[2].strftime("%Y-%m-%d") if hasattr(row[2], 'strftime') else str(row[2])
                } 
                for row in rows
            ]
    except Exception as e:
        print(f"异步获取文档评论失败: {str(e)}")
        return []

async def save_comment_without_suggestion_async(document_id: int, username: str, comment: str) -> int:
    """异步保存评论（不包含suggestion），返回comment_id"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "INSERT INTO comments (document_id, username, comment, suggestion, created_date) VALUES ($1, $2, $3, $4, $5) RETURNING id",
                document_id, username, comment, None, datetime.now().date()
            )
            return row[0] if row else None
    except Exception as e:
        print(f"异步保存评论失败: {str(e)}")
        return None

async def update_comment_suggestion_async(comment_id: int, suggestion: str) -> bool:
    """异步更新评论的suggestion"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                "UPDATE comments SET suggestion = $1 WHERE id = $2",
                suggestion, comment_id
            )
        return True
    except Exception as e:
        print(f"异步更新评论建议失败: {str(e)}")
        return False

async def get_comment_full_async(comment_id: int) -> tuple:
    """异步获取评论的完整信息，包括document_id和suggestion"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT document_id, username, comment, suggestion FROM comments WHERE id = $1",
                comment_id
            )
            return row if row else None
    except Exception as e:
        print(f"异步获取评论信息失败: {str(e)}")
        return None

# 历史记录相关操作
async def save_history_async(document: dict) -> bool:
    """异步保存历史记录，并移动旧文件到historycontent目录"""
    try:
        # 1. 构造historycontent目录和新文件路径
        old_path = document['file_path']
        if not old_path or not os.path.exists(old_path):
            print(f"历史文件不存在: {old_path}")
            return False
        history_dir = os.path.join(os.path.dirname(old_path), '../historycontent')
        history_dir = os.path.abspath(history_dir)
        os.makedirs(history_dir, exist_ok=True)
        name, ext = os.path.splitext(document['filename'])
        timestamp = int(time.time())
        new_filename = f"{name}_{timestamp}{ext}"
        new_path = os.path.join(history_dir, new_filename)
        # 2. 移动文件
        shutil.move(old_path, new_path)
        # 3. 写入数据库，file_path字段为新路径
        pool = await get_pool()
        async with pool.acquire() as conn:
            await conn.execute(
                """INSERT INTO history 
                   (document_id, filename, file_path, classification, username, access, upload_time) 
                   VALUES ($1, $2, $3, $4, $5, $6, $7)""",
                document['id'], document['filename'], new_path, 
                document['classification'], document['username'], document['access'], 
                document['upload_time']
            )
        return True
    except Exception as e:
        print(f"异步保存历史记录失败: {str(e)}")
        return False

async def get_history_async(document_id: int) -> Dict[str, Any]:
    """异步获取历史记录"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT id, document_id, filename, file_path, classification, username, access, upload_time FROM history WHERE document_id = $1 ORDER BY upload_time DESC",
                document_id
            )
            # 直接构建字典，不使用 _row_desc
            history = []
            for row in rows:
                history.append({
                    "id": row[0],
                    "document_id": row[1],
                    "filename": row[2],
                    "file_path": row[3],
                    "classification": row[4],
                    "username": row[5],
                    "access": row[6],
                    "upload_time": row[7].strftime("%Y-%m-%d %H:%M:%S") if hasattr(row[7], 'strftime') else str(row[7])
                })
            return {"code": 200, "data": history}
    except Exception as e:
        print(f"异步获取历史记录失败: {str(e)}")
        return {"code": 500, "data": []} 



async def get_document_full_by_id_async(doc_id: int) -> Optional[tuple]:
    """异步根据ID获取文档完整信息"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT id, filename, file_path, classification, username, access, upload_time, dify_doc_id FROM documents WHERE id = $1",
                doc_id
            )
            return row
    except Exception as e:
        print(f"异步获取文档完整信息失败: {str(e)}")
        return None

async def get_average_comments_count_async() -> float:
    """计算所有文档的平均评论数"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            # 获取每个文档的评论数
            rows = await conn.fetch("""
                SELECT d.id, COUNT(c.id) as comment_count
                FROM documents d
                LEFT JOIN comments c ON d.id = c.document_id
                GROUP BY d.id
            """)
            
            if not rows:
                return 0.0
                
            total_comments = sum(row[1] for row in rows)
            total_documents = len(rows)
            
            return total_comments / total_documents if total_documents > 0 else 0.0
            
    except Exception as e:
        print(f"计算平均评论数失败: {str(e)}")
        return 0.0

async def get_document_comment_count_async(document_id: int) -> int:
    """获取指定文档的评论数"""
    try:
        pool = await get_pool()
        async with pool.acquire() as conn:
            row = await conn.fetchrow(
                "SELECT COUNT(*) FROM comments WHERE document_id = $1",
                document_id
            )
            return row[0] if row else 0
    except Exception as e:
        print(f"获取文档评论数失败: {str(e)}")
        return 0

async def compare_document_comments_with_average_async(document_id: int) -> int:
    """比较文档评论数与平均值，返回0（小于平均值）或1（大于等于平均值）"""
    try:
        # 获取平均评论数
        avg_comments = await get_average_comments_count_async()
        
        # 获取当前文档的评论数
        doc_comments = await get_document_comment_count_async(document_id)
        
        # 如果文档评论数小于平均数，返回0，否则返回1
        return 0 if doc_comments < avg_comments else 1
        
    except Exception as e:
        print(f"比较文档评论数与平均值失败: {str(e)}")
        return 0



