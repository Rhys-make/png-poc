# routers/users.py  
from fastapi import APIRouter, Header
from datetime import timedelta
from db_async import add_user_async, get_user_by_username_async
from models import UserRegister, LoginRequest, UserResponse, TokenResponse, UserRole
from auth_utils import (
    create_access_token, 
    hash_password, 
    verify_password, 
    require_user_decorator,
    ACCESS_TOKEN_EXPIRE_MINUTES
)
import secrets
router = APIRouter(tags=["users"])

@router.post("/register")
async def register(user: UserRegister):
    """用户注册"""
    # 验证密码匹配
    if user.password != user.confirm_password:
        return {"code": 1001, "message": "Passwords do not match"}

    # 验证用户名长度
    if len(user.username.strip()) <= 3:
        return {"code": 1002, "message": "Username must be at least 4 characters"}

    # 检查用户名是否已存在
    existing_user = await get_user_by_username_async(user.username)
    if existing_user:
        return {"code": 1003, "message": "Username already exists"}

    # 哈希密码并创建用户
    hashed_password = hash_password(user.password)
    success = await add_user_async(user.username, hashed_password, user.role.value)
    
    if not success:
        return {"code": 1004, "message": "Registration failed"}

    return {"code": 200, "message": "Registration successful", "data": {"username": user.username, "role": user.role}}

@router.post("/login")
async def login(request: LoginRequest):
    """用户登录"""
    # 获取用户信息
    result = await get_user_by_username_async(request.username)
    if not result:
        return {"code": 1005, "message": "User does not exist"}

    user_id, username, stored_password, role = result  # 更新元组解包

    # 验证密码
    if not verify_password(request.password, stored_password):
        return {"code": 1006, "message": "Incorrect password."}

    # 创建访问令牌
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": username, "role": role, "user_id": user_id},
        expires_delta=access_token_expires
    )

    user_response = UserResponse(id=user_id, username=username, role=UserRole(role))
    
    return TokenResponse(
        code=200,
        token=access_token,
        user=user_response,
        message="Login successful"
    )





