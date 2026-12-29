import os
import secrets
import sys
from pathlib import Path

from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from qdrant_client import models

sys.path.insert(0, str(Path(__file__).parent))

from search import model         
from store import NAME, client

load_dotenv()

app = FastAPI(title="Semantic Document Search")
key_header = APIKeyHeader(name="X-API-Key", auto_error=False)


def require_key(key: str = Security(key_header)):
    expected = os.getenv("API_KEY")
    if not expected or not key or not secrets.compare_digest(key.encode(), expected.encode()):
        raise HTTPException(status_code=401, detail="Invalid API key")


class SearchRequest(BaseModel):
    query: str = Field(min_length=1)
    top_k: int = Field(5, ge=1, le=20)
    doc_type: str | None = None
    source: str | None = None
    min_score: float = Field(0.3, ge=0, le=1)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/search", dependencies=[Depends(require_key)])
def search_documents(req: SearchRequest):
    must = [
        models.FieldCondition(key=k, match=models.MatchValue(value=v))
        for k, v in (("doc_type", req.doc_type), ("source", req.source))
        if v
    ]
    vector = model.encode(req.query).tolist()
    try:
        hits = client.query_points(
            NAME, query=vector, limit=req.top_k,
            query_filter=models.Filter(must=must) if must else None,
            score_threshold=req.min_score,
        ).points
    except Exception:
        raise HTTPException(status_code=503, detail="Vector store unavailable")

    return {"results": [
        {
            "source": h.payload.get("source"),
            "page": h.payload.get("page"),
            "section": h.payload.get("section"),
            "score": round(h.score, 3),
            "text": h.payload.get("text"),
        }
        for h in hits
    ]}


@app.get("/documents", dependencies=[Depends(require_key)])
def list_documents():
    try:
        hits = client.facet(NAME, key="source", limit=1000).hits
    except Exception:
        raise HTTPException(status_code=503, detail="Vector store unavailable")
    return {"documents": [{"source": h.value, "chunks": h.count} for h in hits]}

import tempfile

from fastapi import File, UploadFile

from chunk import chunk_text, enc, make_id
from extract import EXTRACTORS, extract_text


def source_filter(source):
    return models.Filter(must=[
        models.FieldCondition(key="source", match=models.MatchValue(value=source))
    ])


@app.post("/documents", dependencies=[Depends(require_key)])
def upload_document(file: UploadFile = File(...)):
    name = Path(file.filename).name
    suffix = Path(name).suffix.lower()
    if suffix not in EXTRACTORS:
        raise HTTPException(415, "Only PDF, DOCX and TXT are supported")
    data = file.file.read()
    if not data:
        raise HTTPException(400, "File is empty")

    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / name
        path.write_bytes(data)
        pages = extract_text(path)

    chunks = [
        {"id": make_id(name, page["page"], i), "source": name,
         "doc_type": suffix.lstrip("."), "page": page["page"],
         "chunk_index": i, "tokens": len(enc.encode(text)), "text": text,
         "section": page["text"].split("\n")[0].strip()[:80]}
        for page in pages
        for i, text in enumerate(chunk_text(page["text"]))
    ]
    if not chunks:
        raise HTTPException(400, "No readable text in file")

    vectors = model.encode([c["text"] for c in chunks])
    points = [
        models.PointStruct(id=int(c["id"], 16), vector=v.tolist(), payload=c)
        for c, v in zip(chunks, vectors)
    ]
    try:
        client.upload_points(NAME, points, batch_size=64, wait=True)
        stale = source_filter(name)
        stale.must_not = [models.HasIdCondition(has_id=[p.id for p in points])]
        client.delete(NAME, points_selector=models.FilterSelector(filter=stale), wait=True)
    except Exception as e:
        print("UPLOAD ERROR:", repr(e))
        raise HTTPException(503, "Vector store unavailable")
    return {"source": name, "chunks": len(chunks)}


@app.delete("/documents/{source}", dependencies=[Depends(require_key)])
def delete_document(source: str):
    try:
        count = client.count(NAME, count_filter=source_filter(source)).count
        if count:
            selector = models.FilterSelector(filter=source_filter(source))
            client.delete(NAME, points_selector=selector, wait=True)
    except Exception as e:
        print("DELETE ERROR:", repr(e))
        raise HTTPException(503, "Vector store unavailable")
    if not count:
        raise HTTPException(404, "Document not found")
    return {"source": source, "deleted_chunks": count}
