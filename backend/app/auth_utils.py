# auth_utils.py - 认证和权限工具模块
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List, Callable
from fastapi import HTTPException, Depends, Header
from jose import JWTError, jwt
import secrets
from enum import Enum

# JWT配置
SECRET_KEY = "your-secret-key-here-change-in-production"  # 生产环境中应使用环境变量
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15

class UserRole(str, Enum):
    """用户角色枚举"""
    USER = "user"        # 普通用户
    ADMIN = "admin"      # 管理员

class TokenData:
    """Token数据模型"""
    def __init__(self, username: str, role: UserRole, user_id: int):
        self.username = username
        self.role = role
        self.user_id = user_id

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建JWT访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def verify_token(token: str) -> Optional[TokenData]:
    """验证JWT令牌"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        role: str = payload.get("role")
        user_id: int = payload.get("user_id")
        
        if username is None or role is None or user_id is None:
            return None
        
        return TokenData(username=username, role=UserRole(role), user_id=user_id)
    except JWTError:
        return None

async def get_current_user(token: str = Header(None, alias="token")) -> TokenData:
    """获取当前用户 - 基础依赖注入函数"""
    if not token:
        return {"code": 401, "message": "缺少认证令牌"}
    
    token_data = verify_token(token)
    if not token_data:
        return {"code": 401, "message": "无效的认证令牌"}
    
    return token_data

async def require_user(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    """要求普通用户权限的依赖注入装饰器"""
    if current_user.role not in [UserRole.USER, UserRole.ADMIN]:
        return {"code": 403, "message": "权限不足：需要用户权限"}
    return current_user

async def require_admin(current_user: TokenData = Depends(get_current_user)) -> TokenData:
    """要求管理员权限的依赖注入装饰器"""
    if current_user.role != UserRole.ADMIN:
        return {"code": 403, "message": "权限不足：需要管理员权限"}
    return current_user

def hash_password(password: str) -> str:
    """简单的密码哈希（实际项目中应使用bcrypt等更安全的方法）"""
    import hashlib
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return hash_password(plain_password) == hashed_password

# 传统装饰器实现
from functools import wraps

def require_decorator(allowed_roles: List[UserRole]):
    """灵活的权限装饰器，可以指定允许的角色列表"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # 从kwargs中获取token参数
            token = kwargs.get('token')
            if not token:
                return {"code": 401, "message": "缺少认证令牌"}
            
            # 验证token
            token_data = verify_token(token)
            if not token_data:  
                return {"code": 401, "message": "无效的认证令牌"}
            
            # 验证角色权限
            if token_data.role not in allowed_roles:
                roles_str = ", ".join([role.value for role in allowed_roles])
                return {"code": 403, "message": f"权限不足：需要以下角色之一 [{roles_str}]"}
            
            # 移除token参数，设置current_user参数
            kwargs.pop('token', None)
            kwargs['current_user'] = token_data 
            return await func(*args, **kwargs)
        
        return wrapper
    return decorator

# 保留旧的装饰器以保证向后兼容
def require_user_decorator(func: Callable) -> Callable:
    """要求用户权限的装饰器（兼容性保留）"""
    return require_decorator([UserRole.USER, UserRole.ADMIN])(func)

def require_admin_decorator(func: Callable) -> Callable:
    """要求管理员权限的装饰器（兼容性保留）"""
    return require_decorator([UserRole.ADMIN])(func)

# 兼容性函数 - 用于逐步迁移
async def verify_user_access_new(token: str) -> tuple[bool, str, Optional[TokenData]]:
    """新的用户访问验证函数，返回验证结果、消息和用户数据"""
    if not token:
        return False, "请提供Token", None
    
    token_data = verify_token(token)
    if not token_data:
        return False, "Token无效，请重新登录", None
    
    return True, token_data.username, token_data