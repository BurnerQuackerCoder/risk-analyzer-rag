from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams
from app.core.config import settings

def get_qdrant_client() -> QdrantClient:
    """Initializes and returns the Qdrant client."""
    client = QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)
    
    # Check if collection exists
    collections = client.get_collections().collections
    if not any(c.name == settings.collection_name for c in collections):
        # nomic-embed-text outputs vectors with 768 dimensions
        client.create_collection(
            collection_name=settings.collection_name,
            vectors_config=VectorParams(size=768, distance=Distance.COSINE),
        )
        print(f"Collection '{settings.collection_name}' created successfully.")
    else:
        print(f"Collection '{settings.collection_name}' already exists.")
        
    return client

# Initialize a singleton client to be used across the app
qdrant_client = get_qdrant_client()