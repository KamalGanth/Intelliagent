"""
LLM Provider Factory
Manages switching between different LLM providers (Gemini, Ollama, etc.)
"""

import os
from typing import Optional, Dict, Any, Union
from enum import Enum
from dotenv import load_dotenv

load_dotenv()


class LLMProvider(Enum):
    """Available LLM providers"""
    GEMINI = "gemini"
    OLLAMA = "ollama"


class LLMFactory:
    """Factory for creating LLM clients based on configuration"""

    _instances: Dict[str, Any] = {}

    @staticmethod
    def get_provider() -> LLMProvider:
        """Get configured LLM provider"""
        provider = os.getenv("LLM_PROVIDER", "ollama").lower()
        
        if provider == "gemini":
            return LLMProvider.GEMINI
        elif provider == "ollama":
            return LLMProvider.OLLAMA
        else:
            # Default to Ollama for local development
            print(f"Unknown LLM_PROVIDER '{provider}', defaulting to ollama")
            return LLMProvider.OLLAMA

    @staticmethod
    def create_client(provider: Optional[LLMProvider] = None,
                     model_name: Optional[str] = None,
                     **kwargs) -> Union['GeminiClient', 'OllamaClient']:
        """
        Create an LLM client for the specified provider
        
        Args:
            provider: LLM provider (uses env var if not specified)
            model_name: Model name (uses env var or default if not specified)
            **kwargs: Additional arguments for the client
            
        Returns:
            LLM client instance
        """
        if provider is None:
            provider = LLMFactory.get_provider()

        if provider == LLMProvider.GEMINI:
            from utils.gemini_client import GeminiClient
            api_key = kwargs.get('api_key') or os.getenv("GEMINI_API_KEY")
            model = model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            
            if not api_key:
                raise ValueError(
                    "GEMINI_API_KEY not found. "
                    "Set LLM_PROVIDER=ollama to use local Ollama instead."
                )
            return GeminiClient(api_key=api_key, model_name=model)

        elif provider == LLMProvider.OLLAMA:
            from utils.ollama_client import OllamaClient
            base_url = kwargs.get('base_url') or os.getenv(
                "OLLAMA_BASE_URL", 
                "http://localhost:11434"
            )
            model = model_name or os.getenv("OLLAMA_MODEL", "mistral")
            return OllamaClient(base_url=base_url, model_name=model)

        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

    @staticmethod
    def get_client(provider: Optional[LLMProvider] = None,
                  model_name: Optional[str] = None,
                  **kwargs) -> Union['GeminiClient', 'OllamaClient']:
        """
        Get or create a singleton LLM client
        
        Args:
            provider: LLM provider (uses env var if not specified)
            model_name: Model name
            **kwargs: Additional arguments
            
        Returns:
            LLM client instance (singleton per provider/model combo)
        """
        if provider is None:
            provider = LLMFactory.get_provider()

        key = f"{provider.value}:{model_name or 'default'}"
        
        if key not in LLMFactory._instances:
            LLMFactory._instances[key] = LLMFactory.create_client(
                provider=provider,
                model_name=model_name,
                **kwargs
            )

        return LLMFactory._instances[key]


def get_llm_client(model_name: Optional[str] = None) -> Union['GeminiClient', 'OllamaClient']:
    """
    Convenience function to get LLM client using configured provider
    
    Args:
        model_name: Optional override for model name
        
    Returns:
        LLM client instance
    """
    return LLMFactory.get_client(model_name=model_name)
