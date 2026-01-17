# backend/routers/rag.py
import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from utils.q_kb import index_pdfs, search

router = APIRouter()

PDF_DIR = os.path.join(os.path.dirname(__file__), "..", "data", "guidelines")

class IndexOut(BaseModel):
    ok: bool
    chunks: int

class SearchOut(BaseModel):
    ok: bool
    hits: list

@router.post("/rag/index", response_model=IndexOut)
def rag_index():
    if not os.path.isdir(PDF_DIR):
        raise HTTPException(404, detail="guidelines dir not found")
    n = index_pdfs(PDF_DIR)
    return {"ok": True, "chunks": n}

@router.get("/rag/search", response_model=SearchOut)
def rag_search(q: str):
    hits = search(q, k=5)
    return {"ok": True, "hits": hits}
