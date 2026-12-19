# ============ 顶部常量 ============
HOST = "127.0.0.1"
PORT = 8000
UPLOAD_DIR = "./uploads"          # 上传文件临时落盘目录

import os
from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import rag_engine

os.makedirs(UPLOAD_DIR, exist_ok=True)   # 这行：确保上传目录存在

app = FastAPI(title="My RAG API")

class ChatRequest(BaseModel):
    question: str                        # 这行：定义请求体字段，Swagger 会自动识别

@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    """接收 PDF/TXT，存到本地，喂进 rag_engine 建库。"""
    save_path = os.path.join(UPLOAD_DIR, file.filename)   # 这行：拼出保存路径
    with open(save_path, "wb") as f:                       # 这行：以二进制写模式打开
        f.write(await file.read())                         # 这行：异步读上传内容并写入
    n = rag_engine.ingest_file(save_path)                  # 这行：调引擎入库
    return {"status": "ok", "chunks": n, "file": file.filename}  # 这行：返回入库块数

@app.post("/chat")
async def chat(req: ChatRequest):
    """接收问题，检索+DeepSeek回答。"""
    reply = rag_engine.answer(req.question)   # 这行：调引擎拿回答
    return {"reply": reply}                   # 这行：按约定返回

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=HOST, port=PORT)    # 这行：直接 python main_api.py 就能起服务