from fastapi import FastAPI
from app.api.router import router

app = FastAPI(
    title="Enterprise Risk-Report RAG API",
    description="Production-grade API for analyzing complex PDF reports using LLMs and Vector DBs.",
    version="1.0.0"
)

# Include our routes
app.include_router(router, prefix="/api/v1")

@app.get("/")
async def root():
    return {"status": "online", "message": "Risk-Analyzer RAG API is running."}