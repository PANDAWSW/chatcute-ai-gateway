from json import load
from fastapi import FastAPI
import os
from dotenv import load_dotenv
import uvicorn
from pydantic import BaseModel

import google.generativeai as genai

load_dotenv()

app = FastAPI()

class TextItem(BaseModel):
    text: str

class PromptItem(BaseModel):
    prompt: str

api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY environment variable is not set.")

@app.post("/chat")
async def chat_with_gemini(item: PromptItem):
    # 注意：在生产环境中，请使用更安全的方式（如环境变量）来管理您的 API Key。
    genai.configure(api_key=api_key)

    model = genai.GenerativeModel('gemini-3-flash-preview')
    response = model.generate_content(item.prompt)

    # 实际应用中建议增加对 response 的错误处理
    return {"reply": response.text}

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
    return {"message": "Hello, 测控开发工程师"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)