import hashlib
import json
import redis
from chromadb import PersistentClient


redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)

def query_hash(text: str) -> str:
    return hashlib.sha256(text.strip().lower().encode()).hexdigest()


chroma_client = PersistentClient(path="./chroma_db")
chroma_collection = chroma_client.get_or_create_collection("job_embeddings")

query_text = "Python Developer Jobs"
top_k = 5
cache_key = query_hash(query_text)


cached = redis_client.get(cache_key)
if cached:
    print("Loaded from Redis cache\n")
    results = json.loads(cached)
else:
    print("🔍 Querying Chroma\n")
    results = chroma_collection.query(
        query_texts=[query_text],
        n_results=top_k
    )
    redis_client.set(cache_key, json.dumps(results), ex=3600)

print(f" Top {top_k} results for: \"{query_text}\"\n")
for i, (doc, meta) in enumerate(zip(results["documents"][0], results["metadatas"][0]), 1):
    print(f"{i}. {meta.get('title', 'N/A')} at {meta.get('company', 'Unknown')}")
    print(f" Link: {meta.get('url', 'No URL')}")
    print("---")
