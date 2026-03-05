import uuid
from qdrant_client.http.models import PointStruct
from langchain_community.embeddings import OllamaEmbeddings
from app.core.config import settings
from app.core.db import qdrant_client
from app.utils.document_processor import DocumentChunk

# Initialize the embedding model globally within this module
# This prevents the overhead of recreating the connection on every function call
embeddings = OllamaEmbeddings(
    model=settings.embedding_model,
    base_url=settings.ollama_base_url
)

def embed_and_store(chunks: list[DocumentChunk]) -> int:
    """
    Converts document chunks into vector embeddings and stores them in Qdrant.
    Returns the number of successfully inserted chunks.
    """
    if not chunks:
        return 0
        
    # Extract just the text for the embedding model
    texts = [chunk.text for chunk in chunks]
    
    # Generate embeddings in a single batch call for high performance
    vectors = embeddings.embed_documents(texts)
    
    points = []
    for chunk, vector in zip(chunks, vectors):
        point_id = str(uuid.uuid4())
        
        # The payload contains the actual text so the LLM can read it later, 
        # plus any metadata (like page numbers or source file)
        payload = {
            "text": chunk.text,
            **chunk.metadata
        }
        
        points.append(
            PointStruct(
                id=point_id,
                vector=vector,
                payload=payload
            )
        )
        
    # Upsert points into the Qdrant vector database
    qdrant_client.upsert(
        collection_name=settings.collection_name,
        points=points
    )
    
    return len(points)