import hashlib
import json
import pickle
import time
from pathlib import Path

from sentence_transformers import SentenceTransformer
from tqdm import tqdm

MODEL = "all-MiniLM-L6-v2"
CACHE = Path("embeddings_cache.pkl")


def key(text):
    return hashlib.sha1(f"{MODEL}:{text}".encode()).hexdigest()


def load_chunks():
    with open("chunks.jsonl", encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def main():
    chunks = load_chunks()
    cache = pickle.loads(CACHE.read_bytes()) if CACHE.exists() else {}
    todo = [c for c in chunks if key(c["text"]) not in cache]
    print(f"Cache hits: {len(chunks) - len(todo)}")

    start = time.time()
    if todo:
        model = SentenceTransformer(MODEL)
        for i in tqdm(range(0, len(todo), 64)):
            batch = todo[i:i + 64]
            for attempt in range(1, 4):
                try:
                    vectors = model.encode([c["text"] for c in batch])
                    for c, v in zip(batch, vectors):
                        cache[key(c["text"])] = v
                    CACHE.write_bytes(pickle.dumps(cache))
                    break
                except Exception as e:
                    if attempt == 3:
                        with open("failed_batches.log", "a") as log:
                            log.write(f"batch {i // 64}: {e}\n")
                    else:
                        time.sleep(2 ** attempt)

    done = sum(key(c["text"]) in cache for c in chunks)
    print(f"{done} chunks embedded in {time.time() - start:.0f} s | cost: 0 (local model)")
    print("Verify:", "OK" if done == len(chunks) else f"MISSING {len(chunks) - done}")


if __name__ == "__main__":
    main()
