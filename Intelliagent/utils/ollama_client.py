import requests
import json
from typing import Dict, Any, Optional, List
import asyncio
from datetime import datetime


class OllamaClient:
    """
    Wrapper for Ollama Local LLM API
    Provides unified interface matching GeminiClient for seamless integration
    """

    def __init__(self, 
                 base_url: str = "http://localhost:11434",
                 model_name: str = "mistral"):
        """
        Initialize Ollama client
        
        Args:
            base_url: Base URL for Ollama API (default: localhost:11434)
            model_name: Model to use (default: mistral, can be llama2, neural-chat, etc.)
        """
        self.base_url = base_url.rstrip('/')
        self.model_name = model_name
        self._verify_connection()

    def _verify_connection(self) -> bool:
        """Verify Ollama service is running"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                print(f"✓ Ollama connected at {self.base_url}")
                return True
        except requests.exceptions.RequestException as e:
            raise ConnectionError(
                f"Cannot connect to Ollama at {self.base_url}. "
                f"Please ensure Ollama is running: ollama serve\n"
                f"Error: {e}"
            )

    def _available_models(self) -> List[str]:
        """Get list of available models in Ollama"""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            if response.status_code == 200:
                data = response.json()
                return [model['name'] for model in data.get('models', [])]
        except Exception as e:
            print(f"Warning: Could not fetch available models: {e}")
        return []

    async def generate_text(self,
                           prompt: str,
                           temperature: float = 0.7,
                           max_tokens: int = 8000,
                           system_instruction: Optional[str] = None) -> str:
        """
        Generate text using Ollama local model
        
        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 to 2.0)
            max_tokens: Maximum tokens to generate
            system_instruction: System-level instruction for the model
            
        Returns:
            Generated text response
        """
        try:
            # Prepare full prompt with system instruction if provided
            full_prompt = prompt
            if system_instruction:
                full_prompt = f"""{system_instruction}

{prompt}"""

            payload = {
                "model": self.model_name,
                "prompt": full_prompt,
                "temperature": temperature,
                "num_predict": max_tokens,
                "stream": False
            }

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=300  # 5 minute timeout for generation
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('response', '').strip()
            else:
                error_msg = response.text
                print(f"Ollama error ({response.status_code}): {error_msg}")
                return f"Error: {error_msg}"

        except requests.exceptions.Timeout:
            return "Error: Request timeout. Model generation took too long."
        except requests.exceptions.RequestException as e:
            print(f"Error calling Ollama: {e}")
            return f"Error: {str(e)}"
        except Exception as e:
            print(f"Unexpected error in Ollama generation: {e}")
            return f"Error: {str(e)}"

    async def generate_json(self,
                           prompt: str,
                           temperature: float = 0.7,
                           system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate JSON response using Ollama
        
        Args:
            prompt: The input prompt (should request JSON output)
            temperature: Sampling temperature
            system_instruction: System-level instruction
            
        Returns:
            Parsed JSON dictionary
        """
        # Add JSON instruction to prompt
        json_prompt = f"""{prompt}

IMPORTANT: Respond ONLY with valid JSON. No markdown formatting, no code blocks, no explanations.
Just pure JSON starting with {{ and ending with }}.
"""

        response_text = await self.generate_text(
            json_prompt,
            temperature=temperature,
            system_instruction=system_instruction
        )

        # Clean response
        response_text = response_text.strip()

        # Remove markdown code blocks if present
        if response_text.startswith("```json"):
            response_text = response_text[7:]
        if response_text.startswith("```"):
            response_text = response_text[3:]
        if response_text.endswith("```"):
            response_text = response_text[:-3]

        response_text = response_text.strip()

        try:
            return json.loads(response_text)
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON from Ollama: {e}")
            print(f"Response was: {response_text[:200]}")
            return {
                "error": "Failed to parse JSON",
                "raw_response": response_text[:500]
            }

    async def chat(self, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
        """
        Chat conversation with Ollama
        
        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature
            
        Returns:
            Response text
        """
        try:
            # Convert messages to Ollama format
            formatted_messages = []
            for msg in messages:
                formatted_messages.append({
                    "role": msg.get('role', 'user'),
                    "content": msg.get('content', '')
                })

            payload = {
                "model": self.model_name,
                "messages": formatted_messages,
                "temperature": temperature,
                "stream": False
            }

            response = requests.post(
                f"{self.base_url}/api/chat",
                json=payload,
                timeout=300
            )

            if response.status_code == 200:
                result = response.json()
                return result.get('message', {}).get('content', '').strip()
            else:
                return f"Error: {response.text}"

        except Exception as e:
            print(f"Error in Ollama chat: {e}")
            return f"Error: {str(e)}"


# Singleton instance
_ollama_client = None


def get_ollama_client(base_url: str = "http://localhost:11434",
                      model_name: str = "mistral") -> OllamaClient:
    """Get or create Ollama client singleton"""
    global _ollama_client
    if _ollama_client is None:
        _ollama_client = OllamaClient(base_url=base_url, model_name=model_name)
    return _ollama_client
