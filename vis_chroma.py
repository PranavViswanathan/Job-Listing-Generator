from chromadb import PersistentClient
from sklearn.manifold import TSNE
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt

chroma_client = PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("job_embeddings")

results = collection.get(include=["documents", "embeddings", "metadatas"])

documents = results["documents"]
embeddings = results["embeddings"]
metadatas = results["metadatas"]
ids = results["ids"]  

# Cluster & Visualize
kmeans = KMeans(n_clusters=5, random_state=42)
labels = kmeans.fit_predict(embeddings)

tsne = TSNE(n_components=2, perplexity=30, random_state=42)
reduced = tsne.fit_transform(embeddings)

plt.figure(figsize=(10, 8))
for i in range(5):
    cluster = reduced[labels == i]
    plt.scatter(cluster[:, 0], cluster[:, 1], label=f"Cluster {i}", alpha=0.7)

plt.title("ChromaDB Job Embedding Clusters")
plt.legend()
plt.tight_layout()
plt.show()
