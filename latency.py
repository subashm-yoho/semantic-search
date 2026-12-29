import os
import statistics
import time

import httpx
from dotenv import load_dotenv

load_dotenv()
headers = {"X-API-Key": os.getenv("API_KEY")}
queries = [
    "How to file an RTI request online?",
    "How to register a public grievance?",
    "Rules for official government email",
    "Password guidelines for government employees",
    "How to assess policy risks?",
]

times = []
for i in range(20):
    start = time.perf_counter()
    r = httpx.post("http://127.0.0.1:8000/search",
                   json={"query": queries[i % 5], "top_k": 5},
                   headers=headers, timeout=30)
    r.raise_for_status()
    times.append((time.perf_counter() - start) * 1000)

p95 = statistics.quantiles(times, n=20, method="inclusive")[18]
print(f"20 searches | p50: {statistics.median(times):.0f} ms | p95: {p95:.0f} ms")
