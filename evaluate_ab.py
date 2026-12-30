import sys
from pathlib import Path

sys.path.insert(0, "src")

from chunk import chunk_text
from eval_queries import QUERIES
from extract import extract_text
from search import model

pages = [(f.name, p["page"], p["text"])
         for f in sorted(Path("data").iterdir()) if f.is_file()
         for p in extract_text(f)]


def run(name, size, overlap):
    meta, texts = [], []
    for source, page, text in pages:
        for c in chunk_text(text, size, overlap):
            meta.append((source, page))
            texts.append(c)
    vectors = model.encode(texts, normalize_embeddings=True, batch_size=64, show_progress_bar=True)

    ranks = []
    for query, source, page in QUERIES:
        scores = vectors @ model.encode(query, normalize_embeddings=True)
        top = scores.argsort()[::-1][:5]
        rank = next((i for i, j in enumerate(top, 1) if meta[j] == (source, page)), 0)
        ranks.append(rank)

    n = len(ranks)
    h1, h3, h5 = (sum(0 < r <= k for r in ranks) / n for k in (1, 3, 5))
    mrr = sum(1 / r for r in ranks if r) / n
    print(f"{name} | size {size} | chunks {len(texts)} | hit@1 {h1:.2f} | hit@3 {h3:.2f} | hit@5 {h5:.2f} | MRR {mrr:.2f}")
    print("ranks:", ranks)


run("Config A", 256, 50)
run("Config B", 128, 25)
