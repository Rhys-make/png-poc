# models.py
from pydantic import BaseModel
from typing import Optional
from enum import Enum

class UserRole(str, Enum):
    """用户角色枚举"""
    USER = "user"        # 普通用户
    ADMIN = "admin"      # 管理员

class UserRegister(BaseModel):
    username: str
    password: str
    confirm_password: str
    role: Optional[UserRole] = UserRole.USER  # 默认为普通用户

class LoginRequest(BaseModel):
    username: str
    password: str

class UserResponse(BaseModel):
    id: int
    username: str
    role: UserRole

class TokenResponse(BaseModel):
    code: int
    token: str
    user: UserResponse
    message: str

# 阶段名称映射
STAGE_NAMES = {
    "review": "Review", 
    "public_comment": "Public Comment",
    "ballot_approval": "Ballot & Approval",
    "final_publication": "Final Publication"
}

# 状态映射
STATUS_NAMES = {
    0: "Not Started",
    1: "In Progress", 
    2: "Completed"
}

# 状态颜色映射
STATUS_COLORS = {
    0: "grey",
    1: "orange",
    2: "green"
}

# 状态图标映射
STATUS_ICONS = {
    0: "circle",
    1: "clock",
    2: "check"
}
