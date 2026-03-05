import shutil
import os
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from app.utils.document_processor import extract_text_from_pdf, chunk_text
from app.services.embedding_service import embed_and_store
from app.services.llm_service import answer_query
from app.services.llm_service import analyze_report_automatically

router = APIRouter()

# Define Pydantic models for API request/response validation
class QueryRequest(BaseModel):
    question: str

class QueryResponse(BaseModel):
    answer: str

@router.get("/analyze", status_code=200)
async def get_auto_analysis():
    """Triggers the automated JSON extraction for the dashboard."""
    try:
        analysis_data = analyze_report_automatically()
        return analysis_data
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload", status_code=201)
async def upload_document(file: UploadFile = File(...)):
    """Handles PDF upload, processing, and vector storage."""
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    
    file_path = f"data/{file.filename}"
    
    try:
        # Save file to local storage
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Run the RAG ingestion pipeline
        text = extract_text_from_pdf(file_path)
        chunks = chunk_text(text, file.filename)
        count = embed_and_store(chunks)
        
        return {"message": f"Successfully processed {file.filename}", "chunks_inserted": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ask", response_model=QueryResponse)
async def ask_question(request: QueryRequest):
    """Answers questions based on the uploaded documents."""
    try:
        answer = answer_query(request.question)
        return QueryResponse(answer=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))