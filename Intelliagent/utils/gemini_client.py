import google.generativeai as genai
import os
from typing import Dict, Any, Optional
import json
from dotenv import load_dotenv

load_dotenv()


class GeminiClient:
    """
    Wrapper for Google Gemini API
    Provides unified interface for all agent interactions
    """

    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.5-flash"):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")

        genai.configure(api_key=self.api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)

    async def generate_text(self,
                            prompt: str,
                            temperature: float = 0.7,
                            max_tokens: int = 8000,
                            system_instruction: Optional[str] = None) -> str:
        """
        Generate text using Gemini API

        Args:
            prompt: The input prompt
            temperature: Sampling temperature (0.0 to 1.0)
            max_tokens: Maximum tokens to generate
            system_instruction: System-level instruction for the model

        Returns:
            Generated text response
        """
        try:
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            )

            # If system instruction provided, recreate model with it
            if system_instruction:
                model = genai.GenerativeModel(
                    self.model_name,
                    system_instruction=system_instruction
                )
            else:
                model = self.model

            response = model.generate_content(
                prompt,
                generation_config=generation_config
            )

            return response.text

        except Exception as e:
            print(f"Error calling Gemini API: {e}")
            return f"Error: {str(e)}"

    async def generate_json(self,
                            prompt: str,
                            temperature: float = 0.7,
                            system_instruction: Optional[str] = None) -> Dict[str, Any]:
        """
        Generate JSON response using Gemini API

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
            print(f"Failed to parse JSON: {e}")
            print(f"Response was: {response_text[:200]}")
            return {"error": "Failed to parse JSON", "raw_response": response_text}

    async def chat(self, messages: list, temperature: float = 0.7) -> str:
        """
        Chat conversation with Gemini

        Args:
            messages: List of message dicts with 'role' and 'content'
            temperature: Sampling temperature

        Returns:
            Response text
        """
        try:
            chat = self.model.start_chat(history=[])

            # Convert messages to Gemini format
            for msg in messages:
                if msg['role'] == 'user':
                    response = chat.send_message(msg['content'])

            return response.text

        except Exception as e:
            print(f"Error in chat: {e}")
            return f"Error: {str(e)}"


# Singleton instance
_gemini_client = None


def get_gemini_client(model_name: str = "gemini-2.5-flash") -> GeminiClient:
    """Get or create Gemini client singleton"""
    global _gemini_client
    if _gemini_client is None:
        _gemini_client = GeminiClient(model_name=model_name)
    return _gemini_client