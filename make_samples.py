import json
import random

random.seed(1)
docs = {}
with open("chunks.jsonl", encoding="utf-8") as f:
    for line in f:
        c = json.loads(line)
        if c["tokens"] > 150:
            docs.setdefault(c["source"], []).append(c)

sources = sorted(docs)
random.shuffle(sources)

with open("eval_samples.txt", "w", encoding="utf-8") as out:
    for n, source in enumerate(sources[:20], 1):
        c = random.choice(docs[source])
        text = " ".join(c["text"].split())[:250]
        out.write(f"{n}. {source} | page {c['page']}\n{text}\n\n")

print("Saved eval_samples.txt")
