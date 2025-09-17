from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["job_scanner"]
collection = db["linkedin_jobs"]

all_jobs = collection.find()

for job in all_jobs:
    print("Title:", job.get("title", "N/A"))
    print("Company:", job.get("company", "N/A"))
    print("URL:", job.get("url", "N/A"))
    print("ID:", job.get("id", "N/A"))
    print("---")
