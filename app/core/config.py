from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    qdrant_host: str = "localhost"
    qdrant_port: int = 6333
    collection_name: str = "risk_reports"

    ollama_base_url: str
    embedding_model: str = "nomic-embed-text"
    generation_model: str = "llama3.1:latest"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

# Initialize a singleton instance
settings = Settings()