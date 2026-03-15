import aiofiles
import os
from typing import Optional

async def save_file_async(file_path: str, content: bytes) -> bool:
    """异步保存文件"""
    try:
        # 确保目录存在
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(content)
        return True
    except Exception as e:
        print(f"异步保存文件失败: {str(e)}")
        return False

async def read_file_async(file_path: str) -> Optional[bytes]:
    """异步读取文件"""
    try:
        async with aiofiles.open(file_path, 'rb') as f:
            return await f.read()
    except Exception as e:
        print(f"异步读取文件失败: {str(e)}")
        return None

async def ensure_directory_async(directory: str) -> bool:
    """异步确保目录存在"""
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        print(f"创建目录失败: {str(e)}")
        return False 