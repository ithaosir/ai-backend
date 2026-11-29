from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from openai import OpenAI
import json
import os

router = APIRouter()
client = OpenAI(
    api_key=os.environ.get("DEEPSEEK_API_KEY"),  # 从刚才加载的环境变量里拿到密钥
    base_url="https://api.deepseek.com",  # 指定 DeepSeek 的接口地址
)


# --- 定义接收数据的格式 ---
# 告诉后端：前端发过来的数据必须是个 JSON，且必须包含一个字符串类型的 message 字段
class ChatRequest(BaseModel):
    message: str
    history: list = []  # 前端传来的历史消息 [{"role":"user","content":"..."}, ...]


# --- 定义接口 ---
# @router.post("/chat") 是个装饰器，意思是：当有人用 POST 方法访问 /chat 这个路径时，就执行下面的函数
@router.post("/chat")
# 定义异步函数，req 参数会自动接收前端发来的 JSON，并严格按照 ChatRequest 的格式进行校验
async def chat(req: ChatRequest):  # 拿到前端传来的 message，并去掉首尾的空格
    content = req.message.strip()

    # 如果去掉空格后什么都没剩，就抛出 400 错误（相当于 HTTP 状态码 400 Bad Request）
    if not content:
        raise HTTPException(status_code=400, detail="消息内容不能为空")

    try:
        # 尝试执行：向 DeepSeek 发送请求
        response = client.chat.completions.create(
            model="deepseek-chat",  # 指定使用的模型
            messages=[  # 对话历史记录
                {
                    "role": "system",
                    "content": "You are a helpful assistant.",
                },  # 系统设定
                {"role": "user", "content": content},  # 用户的提问
            ],
            stream=False,  # 关闭流式输出，一次性返回完整结果
        )
        # 请求成功，把 AI 的回答提取出来，打包成 JSON 返回给前端
        return {"answer": response.choices[0].message.content}

    except Exception as e:
        # 如果上面发送请求的过程中报错了（比如网络断了、密钥错了），抛出 500 错误
        raise HTTPException(status_code=500, detail=f"模型调用失败: {str(e)}")


@router.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    content = req.message.strip()
    if not content:
        raise HTTPException(status_code=400, detail="消息内容不能为空")

    # ---- 组装带上下文的 messages ----
    messages = [
        {"role": "system", "content": "You are a helpful assistant."},
        *req.history,  # 把前端传来的历史展开进去
        {"role": "user", "content": content},
    ]

    # ---- 异步生成器：边收边吐 ----
    async def event_generator():
        full_reply = ""  # 用来最后拼回上下文
        try:
            stream = client.chat.completions.create(
                model="deepseek-chat",
                messages=messages,
                stream=True,  # 关键：开流式
            )
            for chunk in stream:
                delta = chunk.choices[0].delta.content if chunk.choices else None
                if delta:
                    full_reply += delta
                    # 按 SSE 标准格式发送：data: {json}\n\n
                    yield f"data: {json.dumps({'text': delta}, ensure_ascii=False)}\n\n"
            # 结束标记，告诉前端“本轮回答完成”
            yield f"data: {json.dumps({'done': True, 'full': full_reply}, ensure_ascii=False)}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
