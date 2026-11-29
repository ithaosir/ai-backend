# --- 导入工具 ---
from fastapi import FastAPI  # 导入 FastAPI 核心类
from fastapi.middleware.cors import (
    CORSMiddleware,
)  # 导入跨域处理中间件（解决前端 localhost:5173 访问 localhost:8000 被拦截的问题）

# --- 导入我们自己写的路由 ---
# 从 src 目录 -> ai_my_python 目录 -> chat 文件里，把刚才创建的 router 拿过来，并改名叫 chat_router
from src.chat import router as chat_router
from src.updata import router as upload_router

# --- 创建 FastAPI 应用实例 ---
# 这是整个后端的核心对象，uvicorn 启动时找的就是这个叫 app 的变量
app = FastAPI(title="DeepSeek Backend")

# --- 配置跨域 (CORS) ---
# 浏览器默认不允许网页（5173端口）直接请求另一个端口（8000端口）的接口，必须在这里“开绿灯”
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],  # 允许哪个前端地址访问（开发环境通常是 5173）
    allow_credentials=True,  # 允许携带 Cookie
    allow_methods=["*"],  # 允许所有的请求方法（GET, POST, PUT 等）
    allow_headers=["*"],  # 允许所有的请求头
)

# --- 挂载路由 ---
# 把刚才拿过来的 chat_router 合并到主应用里。这样访问 /chat 时，就会去执行 chat.py 里的逻辑
app.include_router(chat_router)
app.include_router(upload_router)


# --- 定义一个根路径接口 ---
# 当直接在浏览器访问 http://127.0.0.1:8000/ 时，执行这个函数
@app.get("/")
async def root():
    # 返回一个简单的 JSON，用来测试服务是否正常运行
    return {"message": "API is running"}
