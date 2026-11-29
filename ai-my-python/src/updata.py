import os
from fastapi import APIRouter, File, Form, UploadFile

router = APIRouter()

# 1. 创建一个用于存放上传文件的目录
UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# 2. 定义上传接口
@router.post("/uploadfile")
async def upload_file(
    # 接收文件，类型为 UploadFile
    file: UploadFile = File(...),
    # 接收必填的文本表单字段
    username: str = Form(...),
    # 接收可选的文本表单字段
    description: str = Form(None),
):
    # 3. 拼接保存路径并写入本地
    file_location = f"{UPLOAD_DIR}/{file.filename}"

    # 读取文件内容并保存
    with open(file_location, "wb") as buffer:
        # 分块读取避免大文件一次性占满内存
        while chunk := await file.read(1024 * 1024):
            buffer.write(chunk)

    # 4. 返回上传成功的结果
    return {
        "message": "File uploaded successfully!",
        "filename": file.filename,
        "content_type": file.content_type,
        "uploaded_by": username,
        "description": description,
    }
