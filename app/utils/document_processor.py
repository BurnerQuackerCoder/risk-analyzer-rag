import fitz  # PyMuPDF
from pydantic import BaseModel
from langchain.text_splitter import RecursiveCharacterTextSplitter

class DocumentChunk(BaseModel):
    text: str
    metadata: dict[str, str | int]

def extract_text_from_pdf(file_path: str) -> str:
    """Extracts raw text from a PDF file using PyMuPDF."""
    doc = fitz.open(file_path)
    text = ""
    for page in doc:
        # get_text() is highly optimized in PyMuPDF
        text += page.get_text()
    
    if not text.strip():
        raise ValueError(f"No readable text found in {file_path}. It might be a scanned image.")
        
    return text

def chunk_text(text: str, source_name: str) -> list[DocumentChunk]:
    """Splits raw text into manageable chunks with overlap."""
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
        length_function=len,
        is_separator_regex=False,
    )
    
    raw_chunks = text_splitter.split_text(text)
    
    # Wrap in our Pydantic model for strict type validation
    return [
        DocumentChunk(
            text=chunk, 
            metadata={"source": source_name, "chunk_index": i}
        ) 
        for i, chunk in enumerate(raw_chunks)
    ]