import os
from contextlib import asynccontextmanager
import ollama
from fastapi import FastAPI, UploadFile, File, HTTPException

# 初始化 Ollama Async Client
client = ollama.AsyncClient(host=os.getenv("OLLAMA_HOST", "http://ollama:11434"))

MODEL_NAME = "qwen3-vl:4b"

@asynccontextmanager
async def lifespan(app: FastAPI):
    """確保模型已存在，若無則自動下載"""
    print(f"正在檢查模型 {MODEL_NAME}...")
    try:
        await client.pull(MODEL_NAME)
        print("模型就緒！")
    except Exception as e:
        print(f"自動下載失敗，請手動執行 ollama pull: {e}")
    yield

app = FastAPI(lifespan=lifespan)

@app.post("/analyze")
async def analyze_food(file: UploadFile = File(...)):
    content = await file.read()
    
    try:
        # 使用 Ollama 原生 chat 接口，支援多模態
        response = await client.chat(
            model=MODEL_NAME,
            messages=[{
                'role': 'user',
                'content': '請辨識圖中的食物食材，並以繁體中文條列清單。',
                'images': [content] # 直接傳入 bytes，SDK 會處理
            }]
        )
        return {"result": response.message.content}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models")
async def list_local_models():
    """獲取 Ollama 已下載的模型"""
    models = await client.list()
    return [m.model for m in models.models]