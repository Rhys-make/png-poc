# 后端服务说明

本目录为项目的后端部分，基于 Python 开发。

## 主要依赖
- Python 3.x
- FastAPI（如有）
- 其他依赖详见 `requirements.txt`

## 快速启动
1. 安装依赖：
   ```bash
   pip install -r requirements.txt
   ```
2. 启动服务（假设使用 FastAPI + Uvicorn）：
   ```bash
   uvicorn app.main:app --reload
   ```
   > 如有不同启动方式，请根据实际情况调整。

## 目录结构
- `app/`：后端主应用目录
- `requirements.txt`：依赖包列表
- `venv/`：虚拟环境目录（建议本地创建，不建议提交到 git）

## 其他说明
- 请将敏感信息（如数据库密码、密钥等）放在 `.env` 文件中，并确保 `.env` 已加入 `.gitignore`。 