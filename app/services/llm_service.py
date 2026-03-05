from langchain_community.llms import Ollama
from langchain_core.prompts import PromptTemplate
from app.core.config import settings
from app.core.db import qdrant_client
from app.services.embedding_service import embeddings
from pydantic import BaseModel, Field
from typing import List
import json

class RiskItem(BaseModel):
    category: str = Field(description="e.g., Cyber, Compliance, Operational, Financial")
    severity: str = Field(description="Low, Medium, or High")
    description: str

class RiskAnalysisSchema(BaseModel):
    overall_risk_score: int = Field(ge=0, le=100)
    total_risks_found: int
    critical_threats_count: int
    executive_summary: str
    risk_distribution: List[RiskItem]

# Initialize the LLM
"""llm = Ollama(
    model=settings.generation_model,
    base_url=settings.ollama_base_url,
    temperature=0.1 # Low temperature ensures factual, less creative responses
)"""

# Updated LLM instance specifically for JSON extraction
json_llm = Ollama(
    model=settings.generation_model,
    base_url=settings.ollama_base_url,
    format="json", # CRITICAL: Forces Ollama to output valid JSON
    temperature=0
)

def analyze_report_automatically() -> dict:
    """Retrieves context and forces LLM to output a structured risk assessment."""
    context = retrieve_context("What are the specific risks, vulnerabilities, financial threats, and compliance failures mentioned in this document?", limit=10)
    
    prompt = f"""
    You are an expert Risk Underwriter. Analyze the following document context and extract a strict, structured risk assessment.
    
    CRITICAL INSTRUCTIONS:
    - DO NOT use generic or placeholder values. 
    - You MUST read the Context and calculate the actual number of risks found.
    - RETURN ONLY A VALID JSON OBJECT. NO PROSE.
    
    REQUIRED JSON SCHEMA:
    {{
        "analysis_reasoning": "Write 2 sentences explaining your thought process for the score.",
        "overall_risk_score": <integer between 0-100 based on severity of context>,
        "total_risks_found": <count the exact number of risks identified>,
        "critical_threats_count": <count how many of those are High severity>,
        "executive_summary": "A concise summary of the actual findings.",
        "risk_distribution": [
            {{
                "category": "<e.g., Cyber, Financial, Operational>", 
                "severity": "<High, Medium, or Low>", 
                "description": "<Specific detail from context>"
            }}
        ]
    }}

    Context:
    {context}
    """
    
    # We use a slightly higher temperature (0.1) so the model isn't entirely frozen
    json_llm.temperature = 0.1 
    response_str = json_llm.invoke(prompt).strip()
    
    print(f"--- RAW LLM RESPONSE ---\n{response_str}\n------------------------")
    
    try:
        clean_json = response_str.replace("```json", "").replace("```", "").strip()
        data = json.loads(clean_json)
        
        required_keys = ["overall_risk_score", "total_risks_found", "critical_threats_count", "executive_summary", "risk_distribution"]
        for key in required_keys:
            if key not in data:
                data[key] = 0 if "count" in key or "score" in key else "N/A"
                
        if not isinstance(data.get("risk_distribution"), list):
            if isinstance(data.get("risk_distribution"), dict):
                data["risk_distribution"] = [data["risk_distribution"]]
            else:
                data["risk_distribution"] = []
                
        return data
    except Exception as e:
        print(f"Critical Parsing Error: {e}")
        return {"error": str(e), "raw_response": response_str}


def retrieve_context(query: str, limit: int = 3) -> str:
    """
    Converts the user query into a vector and searches Qdrant for the closest chunks.
    """
    # 1. Embed the user's question
    query_vector = embeddings.embed_query(query)
    
    # 2. Search the vector database
    search_results = qdrant_client.search(
        collection_name=settings.collection_name,
        query_vector=query_vector,
        limit=limit
    )
    
    # 3. Combine the retrieved text chunks into a single string
    if not search_results:
        return ""
        
    context_chunks = [hit.payload.get("text", "") for hit in search_results if hit.payload]
    return "\n\n---\n\n".join(context_chunks)

def answer_query(query: str) -> str:
    """
    The main RAG pipeline: Retrieves context and generates an LLM response.
    """
    # Step A: Get relevant documents
    context = retrieve_context(query)
    
    if not context:
        return "I could not find any relevant information in the uploaded reports to answer your question."
    
    # Step B: Construct the prompt
    prompt_template = PromptTemplate(
        input_variables=["context", "question"],
        template="""You are an expert risk analyst. Use the following pieces of retrieved context to answer the question. 
        If you don't know the answer based on the context, just say that you don't know. Do not make up information.
        
        Context:
        {context}
        
        Question: {question}
        
        Answer:"""
    )
    
    formatted_prompt = prompt_template.format(context=context, question=query)
    
    # Step C: Generate the answer using LLaMA
    response = llm.invoke(formatted_prompt)
    
    return response