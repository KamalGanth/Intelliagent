import os
from typing import Dict, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()


class ModelConfig(BaseModel):
    provider: str = "ollama"  # "gemini" or "ollama" (local)
    model_name: str = "mistral"  # For Ollama; "gemini-2.5-flash" for Gemini
    temperature: float = 0.7
    max_tokens: int = 8000
    # 
    # Ollama Models (run locally):
    # - "mistral" - Fast, good reasoning
    # - "neural-chat" - Optimized for chat
    # - "llama2" - Robust general purpose
    # - "dolphin-mixtral" - Advanced reasoning
    # 
    # Gemini Models (requires API key):
    # - "gemini-2.5-flash" - Free tier, fast
    # - "gemini-1.5-flash" - Fastest option
    # - "gemini-1.5-pro" - More capable
    #
    # Ollama setup: Install from https://ollama.ai, then run:
    # $ ollama pull mistral
    # $ ollama serve
    ollama_base_url: str = "http://localhost:11434"  # Ollama server URL
    gemini_api_key_env: str = "GEMINI_API_KEY"  # Environment variable for Gemini key


class RAGConfig(BaseModel):
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    chunk_size: int = 512
    chunk_overlap: int = 50
    top_k: int = 5
    similarity_threshold: float = 0.7


class KnowledgeGraphConfig(BaseModel):
    max_depth: int = 3
    min_confidence: float = 0.6
    use_neo4j: bool = True  # Use Neo4j backend if available
    backend: str = "neo4j"  # "neo4j" or "in_memory"


class Neo4jConfig(BaseModel):
    """Neo4j database configuration"""
    uri: str = "bolt://localhost:7687"  # Default to local Neo4j
    username: str = "neo4j"
    password: str = "password"
    database: str = "neo4j"
    max_connection_lifetime: int = 3600
    max_pool_size: int = 50


class VerificationConfig(BaseModel):
    enable_fact_check: bool = True
    confidence_threshold: float = 0.75


class IntelliAgentConfig(BaseModel):
    model: ModelConfig = Field(default_factory=ModelConfig)
    rag: RAGConfig = Field(default_factory=RAGConfig)
    knowledge_graph: KnowledgeGraphConfig = Field(default_factory=KnowledgeGraphConfig)
    verification: VerificationConfig = Field(default_factory=VerificationConfig)
    neo4j: Neo4jConfig = Field(default_factory=Neo4jConfig)
    api_keys: Dict[str, str] = Field(default_factory=dict)
    log_level: str = "INFO"

    @classmethod
    def from_env(cls):
        return cls(
            neo4j=Neo4jConfig(
                uri=os.getenv("NEO4J_URI", "bolt://localhost:7687"),
                username=os.getenv("NEO4J_USERNAME", os.getenv("NEO4J_USER", "neo4j")),
                password=os.getenv("NEO4J_PASSWORD", os.getenv("NEO4J_PASS", os.getenv("NEO4J_PASSWORD", "password"))),
                database=os.getenv("NEO4J_DATABASE", "neo4j"),
            ),
            api_keys={
                "gemini": os.getenv("GEMINI_API_KEY", ""),
            }
        )