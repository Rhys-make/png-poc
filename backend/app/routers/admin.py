from fastapi import APIRouter, Form, Query, Header
from typing import Optional
from db_async import (
    get_all_users_async, 
    get_user_by_id_async,
    add_user_async, 
    update_user_async, 
    delete_user_async,
    check_username_exists_async       
)
from auth_utils import require_decorator, UserRole, hash_password
from models import UserRole

router = APIRouter(tags=["admin"])





@router.get("/admin/users")
@require_decorator([UserRole.ADMIN])
async def get_all_users(
    username: Optional[str] = Query(None, description="用户名关键字搜索"),
    token: str = Header(None),
    current_user=None
):
    """获取所有用户列表，支持username模糊搜索（需要管理员权限）"""
    # 调用数据库函数，传入username过滤条件
    users = await get_all_users_async(username)
    
    user_list = [
        {
            "id": user[0],
            "username": user[1],
            "role": user[3] if len(user) > 3 else "user"  # 包含角色信息，不返回密码
        }
        for user in users
    ]
    
    return {
        "code": 200,
        "message": "User list retrieved successfully",
        "data": user_list
    }

@router.post("/admin/users")
@require_decorator([UserRole.ADMIN])
async def create_user(
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(UserRole.USER.value),
    token: str = Header(None),
    current_user=None
):
    """创建新用户（需要管理员权限）"""
    # 验证输入
    if not username or not username.strip():
        return {"code": 1007, "message": "Username cannot be empty"}
    
    if not password or not password.strip():
        return {"code": 1008, "message": "Password cannot be empty"}
    
    # 验证角色
    if role not in [UserRole.USER.value, UserRole.ADMIN.value]:
        return {"code": 1009, "message": "Invalid user role"}
    
    username = username.strip()
    password = password.strip()
    
    # 检查用户名是否已存在
    exists = await check_username_exists_async(username)
    if exists:
        return {"code": 1010, "message": f"Username '{username}' already exists"}
    
    # 哈希密码并创建用户
    hashed_password = hash_password(password)
    success = await add_user_async(username, hashed_password, role)
    if not success:
        return {"code": 1011, "message": "Failed to create user"}
    
    return {
        "code": 200,
        "message": "User created successfully",
        "data": {
            "username": username,
            "role": role
        }
    }

@router.put("/admin/users/{user_id}")
@require_decorator([UserRole.ADMIN])
async def update_user(
    user_id: int,
    username: str = Form(...),
    password: str = Form(...),
    role: str = Form(...),
    token: str = Header(None),
    current_user=None
):
    """更新用户信息（需要管理员权限）"""
    # 验证输入
    if not username or not username.strip():
        return {"code": 1014, "message": "Username cannot be empty"}
    
    if not password or not password.strip():
        return {"code": 1015, "message": "Password cannot be empty"}
    
    # 验证角色
    if role not in [UserRole.USER.value, UserRole.ADMIN.value]:
        return {"code": 1016, "message": "Invalid user role"}
    
    username = username.strip()
    password = password.strip()
    
    # 检查用户是否存在
    user = await get_user_by_id_async(user_id)
    if not user:
        return {"code": 1017, "message": "User does not exist"}
    
    # 检查用户名是否被其他用户占用
    exists = await check_username_exists_async(username, user_id)
    if exists:
        return {"code": 1012, "message": f"Username '{username}' is already used by another user"}
    
    # 哈希密码并更新用户
    hashed_password = hash_password(password)
    success = await update_user_async(user_id, username, hashed_password, role)
    if not success:
        return {"code": 1013, "message": "Failed to update user"}
    
    return {
        "code": 200,
        "message": "User updated successfully",
        "data": {
            "user_id": user_id,
            "username": username,
            "role": role
        }
    }

@router.delete("/admin/users/{user_id}")
@require_decorator([UserRole.ADMIN])
async def delete_user(
    user_id: int,
    token: str = Header(None),
    current_user=None
):
    """删除用户（需要管理员权限）"""
    # 检查用户是否存在
    user = await get_user_by_id_async(user_id)
    if not user:
        return {"code": 1020, "message": "User does not exist"}
    
    # 防止删除自己
    if user_id == current_user.user_id:
        return {"code": 1018, "message": "Cannot delete your own account"}
    
    # 删除用户
    success = await delete_user_async(user_id)
    if not success:
        return {"code": 1019, "message": "Failed to delete user"}
    
    return {
        "code": 200,
        "message": "User deleted successfully",
        "data": {
            "user_id": user_id,
            "username": user[1]
        }
    }



