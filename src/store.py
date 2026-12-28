import pickle

from qdrant_client import QdrantClient, models

from embed import CACHE, key, load_chunks

NAME = "documents"
client = QdrantClient(url="http://localhost:6333")


def main():
    chunks = load_chunks()
    cache = pickle.loads(CACHE.read_bytes())

    if client.collection_exists(NAME):
        client.delete_collection(NAME)
    client.create_collection(
        NAME,
        vectors_config=models.VectorParams(size=384, distance=models.Distance.COSINE),
        hnsw_config=models.HnswConfigDiff(m=16, ef_construct=100),
        optimizers_config=models.OptimizersConfigDiff(indexing_threshold=100),
    )
    for field in ("doc_type", "source"):
        client.create_payload_index(NAME, field, models.PayloadSchemaType.KEYWORD)

    points = [
        models.PointStruct(id=int(c["id"], 16), vector=cache[key(c["text"])].tolist(), payload=c)
        for c in chunks
    ]
    client.upload_points(NAME, points, batch_size=64, wait=True)
    print(f"Stored {client.count(NAME).count} of {len(chunks)} chunks")


if __name__ == "__main__":
    main()
