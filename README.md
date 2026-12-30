## Semantic Document Search
Search PDF, DOCX and TXT documents by meaning. Built with FastAPI, Sentence Transformers (all-MiniLM-L6-v2, 384 dimensions) and Qdrant (HNSW, cosine).

## Architecture
## flowchart LR
    A[PDF / DOCX / TXT] --> B[extract.py] --> C[chunk.py<br>128 tokens, 25 overlap] --> D[embed.py<br>MiniLM + cache] --> E[(Qdrant)]
    U[Client] -->|X-API-Key| F[FastAPI api.py]
    F -->|embed query, filter| E
    F -->|upload / delete| E
## Setup
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pip install fastapi uvicorn python-dotenv python-multipart pytest httpx
docker run -d --name qdrant -p 6333:6333 -v qdrant_data:/qdrant/storage qdrant/qdrant
Create a .env file (never commit it):

## API_KEY=your-secret-key
After a restart, run docker start qdrant.

## How to index
Put documents in data/, then run:

python src/chunk.py
python src/embed.py
python src/store.py
store.py rebuilds the collection from data/, so documents added only through the API are removed.

## Run
python -m uvicorn src.api:app --reload
Interactive docs: http://127.0.0.1:8000/docs

## API
Endpoint	Purpose	Status codes
GET /health	Health check	200
POST /search	Ranked chunks	200, 401, 422, 503
GET /documents	Indexed documents	200, 401, 503
POST /documents	Upload and index	200, 400, 401, 415, 503
DELETE /documents/{source}	Remove a document	200, 401, 404, 503

All endpoints except /health need the X-API-Key header.

/search body: query, top_k (1-20, default 5), doc_type, source, min_score (default 0.3).

$h = @{ "X-API-Key" = "your-secret-key" }
$body = @{ query = "How to file an RTI request?"; top_k = 3; doc_type = "pdf" } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8000/search -Method Post -Headers $h -ContentType "application/json" -Body $body

curl.exe -X POST http://127.0.0.1:8000/documents -H "X-API-Key: your-secret-key" -F "file=@test.txt"
curl.exe -X DELETE http://127.0.0.1:8000/documents/test.txt -H "X-API-Key: your-secret-key"
Tests and latency
python -m pytest tests -v
python latency.py
Latency over 20 searches: p50: ___ ms, p95: ___ ms

## Evaluation
20 queries with an expected document and page (eval_queries.py). A hit needs both to match. Run with python evaluate_ab.py.

Config	Chunk / overlap	Chunks	hit@1	hit@3	hit@5	MRR
A	256 / 50	1640	0.35	0.55	0.65	0.46
B (used)	128 / 25	2999	0.55	0.55	0.70	0.58

Worst queries (missed in both configs)
Query	Observation (Config A)	Proposed fix (not yet tested)
Risk assessment and mitigation plan	Right document, wrong page	Metadata: add the document title to each chunk
Scope and target audience of information security guidelines	A similarly titled document ranked first	Metadata: filter by source
How often should risks to assets be assessed?	General question, another risk document ranked first	Metadata filter or reranking

## Limitations
1. Some results look unrelated because search always returns the nearest chunks above min_score, even when no chunk really answers the query.
2. section is the first line of the page. For PDFs this is often a page header, not a true heading.
3. Scanned PDFs without text are skipped (no OCR in this pipeline).
4. A wrong file extension (an Office file saved as .txt) gets indexed as garbage text.
5. The evaluation set is small and written from sampled chunks, so scores are only indicative.
## Updating documents
Upload a file with the same name: the new chunks are stored and the old ones for that source are removed. Use DELETE /documents/{source} to remove a document.

