from sentence_transformers import SentenceTransformer
import chromadb

client = chromadb.PersistentClient(path="./chroma_db")

collection = client.get_or_create_collection("zoho_manuals")
MODEL = SentenceTransformer("all-MiniLM-L6-v2")
# Warm-up call to initialize the model in the main process
MODEL.encode(["dummy sentence"])

def embed_and_store(ids, documents, metadatas):
    embeddings = MODEL.encode(documents, convert_to_numpy=True).tolist()
    collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=embeddings)
