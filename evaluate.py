import sys

sys.path.insert(0, "src")

from eval_queries import QUERIES
from search import model
from store import NAME, client

ranks = []
for query, source, page in QUERIES:
    hits = client.query_points(NAME, query=model.encode(query).tolist(), limit=5).points
    rank = 0
    for i, h in enumerate(hits, 1):
        if h.payload["source"] == source and h.payload["page"] == page:
            rank = i
            break
    ranks.append(rank)
    top = f"{hits[0].payload['source']} p{hits[0].payload['page']}" if hits else "-"
    print(f"rank {rank} | {query[:50]} | expected {source} p{page} | got {top}")

n = len(ranks)
for k in (1, 3, 5):
    print(f"hit@{k}: {sum(1 for r in ranks if 0 < r <= k) / n:.2f}")
print(f"MRR: {sum(1 / r for r in ranks if r) / n:.2f}")