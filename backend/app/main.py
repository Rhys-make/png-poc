from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os
from init_db import init_all_tables
from routers import users, documents, comment, history, admin

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 获取 content 目录的绝对路径
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(BASE_DIR, "content")

# 挂载静态文件目录
app.mount("/content", StaticFiles(directory=CONTENT_DIR), name="content")

@app.on_event("startup")
async def startup_event():
    """应用启动时初始化数据库表"""
    await init_all_tables()

app.include_router(users.router,prefix="/api")
app.include_router(documents.router,prefix="/api"   )
app.include_router(comment.router,prefix="/api")
app.include_router(history.router,prefix="/api")
app.include_router(admin.router,prefix="/api")
