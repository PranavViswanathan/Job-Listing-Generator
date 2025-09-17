import os
from dotenv import load_dotenv
import requests
from pymongo import MongoClient, errors



load_dotenv()

API_HOST = os.getenv("API_HOST") 
API_KEY = os.getenv("API_KEY")    
MONGO_URL = os.getenv("MONGO_DB_URL")

client = MongoClient("mongodb://localhost:27017/")
db = client["job_scanner"]
collection = db["linkedin_jobs"]

url = f"https://{API_HOST}/search-jobs-v2"

params = {
    "keywords": "python",
    "datePosted": "past24Hours",
    "jobType": "Internship",  
    "sort": "mostRelevent",  
    "locationId": 92000000
}

headers = {
    "x-rapidapi-host": API_HOST,
    "x-rapidapi-key": API_KEY
}

print("Sending request to:", url)

try:
    response = requests.get(url, params=params, headers=headers, timeout=10)
    print("Status Code:", response.status_code)

    if response.status_code != 200:
        print("Failed to fetch jobs:", response.text)
        exit()

    data = response.json()
    jobs = data.get("data", [])

    print(f"Fetched {len(jobs)} job(s).")

    client = MongoClient("mongodb://localhost:27017/")
    db = client["job_scanner"]
    collection = db["linkedin_jobs"]

    collection.create_index(
        [("url", 1), ("id", 1), ("title", 1), ("company", 1)],
        unique=True,
        name="job_unique_index"
    )
    try:
        collection.insert_many(jobs, ordered=False)
        print(f"Inserted {len(jobs)} job(s) into MongoDB.")
    except errors.BulkWriteError as bwe:
        inserted_count = len(jobs) - len(bwe.details["writeErrors"])
        print(f"Inserted {inserted_count} new job(s), skipped duplicates.")
    for job in jobs:
        print("Title:", job["title"])
        print("Company:", job["company"])
        print("Link:", job["url"])
        print("---")

except requests.exceptions.Timeout:
    print("Request timed out.")
except requests.exceptions.RequestException as e:
    print("Request failed:", e)
except Exception as db_error:
    print("MongoDB Error:", db_error)


