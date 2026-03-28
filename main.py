from fastapi import FastAPI
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
import os
import sqlite3
from dotenv import load_dotenv
import uvicorn
from pydantic import BaseModel

from openai import AsyncOpenAI

load_dotenv()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
DB_PATH = os.path.join(BASE_DIR, "history.db")

DEFAULT_SYSTEM_CONTENT = "你是一个有用的AI助手。"


def init_db() -> None:
    """在同级目录创建 history.db，并建表 messages（id, role, content）。"""
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL
            )
            """
        )
        cur = conn.execute("SELECT COUNT(*) FROM messages")
        if cur.fetchone()[0] == 0:
            conn.execute(
                "INSERT INTO messages (role, content) VALUES (?, ?)",
                ("system", DEFAULT_SYSTEM_CONTENT),
            )
        conn.commit()
    finally:
        conn.close()


def get_chat_history() -> list[dict[str, str]]:
    """从数据库读取全部消息，组装为 DeepSeek/OpenAI 所需的 messages 列表。"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        cur = conn.execute(
            "SELECT id, role, content FROM messages ORDER BY id"
        )
        rows = cur.fetchall()
        if not rows:
            conn.execute(
                "INSERT INTO messages (role, content) VALUES (?, ?)",
                ("system", DEFAULT_SYSTEM_CONTENT),
            )
            conn.commit()
            return [{"role": "system", "content": DEFAULT_SYSTEM_CONTENT}]
        return [{"role": r["role"], "content": r["content"]} for r in rows]
    finally:
        conn.close()


def insert_message(role: str, content: str) -> None:
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT INTO messages (role, content) VALUES (?, ?)",
            (role, content),
        )
        conn.commit()
    finally:
        conn.close()


app = FastAPI()


@app.on_event("startup")
def _on_startup() -> None:
    init_db()

class TextItem(BaseModel):
    text: str

class PromptItem(BaseModel):
    prompt: str

api_key = os.getenv("DEEPSEEK_API_KEY")
if not api_key:
    raise ValueError("API_KEY environment variable is not set.")

client = AsyncOpenAI(api_key=api_key, base_url="https://api.deepseek.com")

# 挂载前端静态文件（例如 /static/index.html、图片等）
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.post("/chat")
async def chat_with_deepseek(item: PromptItem):
    try:
        response = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "你是一个有用的AI助手。"},
                {"role": "user", "content": item.prompt},
            ],
        )
        reply_text = response.choices[0].message.content
        return {"reply": reply_text}
    except Exception as e:
        return {"error": str(e)}


@app.post("/chat/stream")
async def chat_with_deepseek_stream(item: PromptItem):
    insert_message("user", item.prompt)
    messages_for_api = get_chat_history()

    async def event_generator():
        full_reply = ""
        try:
            stream = await client.chat.completions.create(
                model="deepseek-chat",
                messages=messages_for_api,
                stream=True,
            )

            async for chunk in stream:
                # OpenAI/DeepSeek 兼容的流格式：delta.content 中是增量文本
                choices = getattr(chunk, "choices", None) or []
                if not choices:
                    continue
                delta = getattr(choices[0], "delta", None)
                if not delta:
                    continue
                content = getattr(delta, "content", None)
                if not content:
                    continue

                # 这里简单按 SSE 文本事件输出，前端按行解析即可
                full_reply += content
                yield content

            insert_message("assistant", full_reply)
        except Exception as e:
            # 出错时也输出一段文本，便于前端显示
            yield f"[error]{str(e)}"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

@app.post("/process_text")
async def process_text(item: TextItem):
    return {
        "original_text": item.text,
        "length": len(item.text),
        "uppercase_text": item.text.upper(),
    }

@app.get("/hello/{name}")
async def hello_name(name: str):
    return {"message": f"Hello, {name}，欢迎来到测控开发世界"}


@app.get("/")
async def read_root():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"), media_type="text/html")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)