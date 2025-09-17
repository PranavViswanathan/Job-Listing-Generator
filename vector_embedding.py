from pymongo import MongoClient
from sentence_transformers import SentenceTransformer
import chromadb

client = MongoClient("mongodb://localhost:27017/")
collection = client["job_scanner"]["linkedin_jobs"]

model = SentenceTransformer("all-MiniLM-L6-v2") 

chroma_client = chromadb.PersistentClient(path="./chroma_db")
chroma_collection = chroma_client.get_or_create_collection(name="job_embeddings")

documents = []
metadatas = []
ids = []

for job in collection.find():
    title = job.get("title", "")
    url = job.get("url", "")
    job_id = str(job.get("id", ""))
    mongo_id = str(job.get("_id"))

    company_data = job.get("company", {})
    if isinstance(company_data, dict):
        company_name = company_data.get("name", "")
        company_url = company_data.get("url", "")
    else:
        company_name = str(company_data)
        company_url = ""
    description = job.get("description", "")
    text = f"{title} at {company_name}: {description}"

    documents.append(text)
    metadatas.append({
        "title": title,
        "company": company_name,
        "company_url": company_url,
        "url": url,
        "id": job_id
    })
    ids.append(mongo_id)

embeddings = model.encode(documents)

chroma_collection.add(
    documents=documents,
    embeddings=embeddings,
    metadatas=metadatas,
    ids=ids
)

print(f"Stored {len(ids)} job vectors in Chroma.")
