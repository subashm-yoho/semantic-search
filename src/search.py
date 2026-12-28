from qdrant_client import models
from sentence_transformers import SentenceTransformer

from embed import MODEL
from store import NAME, client

model = SentenceTransformer(MODEL)

QUERIES = [
    "How to file an RTI request online?",
    "How to register a public grievance?",
    "Rules for official government email",
    "National cyber security policy objectives",
    "Password guidelines for government employees",
    "How to apply for Gramin Dak Sevak online?",
    "MDO portal user creation steps",
    "What sections should a policy template have?",
    "How to assess policy risks?",
    "IT security policy of Ministry of AYUSH",
]


def search(query, top_k=3, filters=None, min_score=0.3):
    condition = None
    if filters:
        condition = models.Filter(must=[
            models.FieldCondition(key=k, match=models.MatchValue(value=v))
            for k, v in filters.items()
        ])
    hits = client.query_points(
        NAME, query=model.encode(query).tolist(), limit=top_k,
        query_filter=condition, score_threshold=min_score,
    ).points

    print(f"\nQ: {query}  {filters or ''}")
    if not hits:
        print("  No result above threshold")
    for h in hits:
        p = h.payload
        snippet = " ".join(p["text"].split())[:100]
        print(f"  {p['source']} | page {p['page']} | {h.score:.3f} | {snippet}")
    return hits


if __name__ == "__main__":
    for q in QUERIES:
        search(q)
    search("policy purpose and scope", filters={"doc_type": "docx"})
    search("best biryani recipe")
