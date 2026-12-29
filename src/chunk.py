import hashlib
import json
from pathlib import Path

import tiktoken

from extract import extract_text

enc = tiktoken.get_encoding("cl100k_base")


def chunk_text(text, size=256, overlap=50):
    tokens = enc.encode(text)
    chunks = []
    for start in range(0, len(tokens), size - overlap):
        chunks.append(enc.decode(tokens[start:start + size]))
        if start + size >= len(tokens):
            break
    return chunks


def make_id(source, page, index):
    return hashlib.sha1(f"{source}:{page}:{index}".encode()).hexdigest()[:16]


def main():
    records = []
    for f in sorted(Path("data").iterdir()):
        count = 0
        for page in extract_text(f):
            for i, text in enumerate(chunk_text(page["text"])):
                records.append({
                    "id": make_id(f.name, page["page"], i),
                    "source": f.name,
                    "doc_type": f.suffix.lstrip(".").lower(),
                    "page": page["page"],
                    "section": page["text"].split("\n")[0].strip()[:80],
                    "chunk_index": i,
                    "tokens": len(enc.encode(text)),
                    "text": text,
                })
                count += 1
        print(f"{f.name[:40]:40} {count:5} chunks")

    with open("chunks.jsonl", "w", encoding="utf-8") as out:
        for r in records:
            out.write(json.dumps(r, ensure_ascii=False) + "\n")

    sizes = [r["tokens"] for r in records]
    print(f"\nTotal chunks: {len(records)}")
    print(f"Average tokens: {sum(sizes) / len(sizes):.0f}")
    print(f"Smallest: {min(sizes)} | Largest: {max(sizes)}")


if __name__ == "__main__":
    main()
