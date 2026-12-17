"""
FastAPI backend exposing the RAG pipeline as an HTTP API.

Run with:
    uvicorn app.main:app --reload --port 8000
"""

import time
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.rag import RAGPipeline

app = FastAPI(title="Support RAG Assistant", version="1.0.0")

# Loaded once at startup, reused across requests
_pipeline: RAGPipeline | None = None


@app.on_event("startup")
def load_pipeline():
    global _pipeline
    _pipeline = RAGPipeline()


class AskRequest(BaseModel):
    question: str
    top_k: int = 5


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    latency_seconds: float


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(req: AskRequest):
    if not req.question or not req.question.strip():
        raise HTTPException(status_code=400, detail="question must not be empty")

    start = time.time()
    try:
        result = _pipeline.ask(req.question, top_k=req.top_k)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG pipeline error: {e}")
    latency = time.time() - start

    return AskResponse(answer=result["answer"], sources=result["sources"], latency_seconds=round(latency, 2))
