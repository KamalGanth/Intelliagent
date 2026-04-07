"""
Test script for Ollama LLM integration
Run this to verify Ollama is working correctly
"""

import asyncio
import sys
import os
from typing import Optional

# Handle Windows asyncio
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

# Make sure we can import from the project
from utils.ollama_client import OllamaClient
from utils.llm_factory import LLMFactory, LLMProvider, get_llm_client


async def test_ollama_connection():
    """Test basic Ollama connectivity"""
    print("\n" + "="*60)
    print("TEST 1: Ollama Connection")
    print("="*60)
    
    try:
        client = OllamaClient()
        print("✓ Successfully connected to Ollama at http://localhost:11434")
        print(f"✓ Using model: {client.model_name}")
        return True
    except ConnectionError as e:
        print(f"✗ Connection failed: {e}")
        print("\nTo fix this:")
        print("  1. Install Ollama from https://ollama.ai")
        print("  2. Run: ollama serve")
        print("  3. In another terminal, pull a model:")
        print("     ollama pull mistral")
        return False


async def test_text_generation():
    """Test text generation"""
    print("\n" + "="*60)
    print("TEST 2: Text Generation")
    print("="*60)
    
    try:
        client = OllamaClient()
        prompt = "Write a very short haiku about artificial intelligence in JSON format like {\"haiku\": \"line1\\nline2\\nline3\"}"
        
        print(f"\nPrompt: {prompt}")
        print("\nGenerating response...")
        
        response = await client.generate_text(prompt, max_tokens=100)
        print(f"\nResponse:\n{response}")
        
        if response and "Error" not in response:
            print("\n✓ Text generation successful!")
            return True
        else:
            print("\n✗ Text generation failed")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def test_json_generation():
    """Test JSON generation"""
    print("\n" + "="*60)
    print("TEST 3: JSON Generation")
    print("="*60)
    
    try:
        client = OllamaClient()
        prompt = """Generate a small JSON object with these keys:
        - name (string)
        - description (string)
        - confidence (number between 0 and 1)
        
        Topic: Artificial Intelligence"""
        
        print(f"Prompt: {prompt}\n")
        print("Generating JSON...")
        
        response = await client.generate_json(prompt, temperature=0.5)
        
        import json
        print(f"\nGenerated JSON:\n{json.dumps(response, indent=2)}")
        
        if "error" not in response:
            print("\n✓ JSON generation successful!")
            return True
        else:
            print(f"\n✗ JSON generation returned error: {response['error']}")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def test_chat():
    """Test chat functionality"""
    print("\n" + "="*60)
    print("TEST 4: Chat Functionality")
    print("="*60)
    
    try:
        client = OllamaClient()
        messages = [
            {"role": "user", "content": "Hello! What is your name?"},
            {"role": "assistant", "content": "Hello! I'm an AI assistant."},
            {"role": "user", "content": "What can you do?"}
        ]
        
        print("Simulating chat conversation...")
        print("User: Hello! What is your name?")
        print("Assistant: Hello! I'm an AI assistant.")
        print("User: What can you do?")
        print("\nGenerating response...")
        
        response = await client.chat(messages, temperature=0.7)
        print(f"\nAssistant: {response}")
        
        if response and "Error" not in response:
            print("\n✓ Chat successful!")
            return True
        else:
            print("\n✗ Chat failed")
            return False
            
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def test_llm_factory():
    """Test LLM Factory provider selection"""
    print("\n" + "="*60)
    print("TEST 5: LLM Factory")
    print("="*60)
    
    try:
        # Test get_provider()
        provider = LLMFactory.get_provider()
        print(f"✓ Detected provider from environment: {provider.value}")
        
        # Test get_client()
        client = get_llm_client()
        print(f"✓ Got LLM client: {type(client).__name__}")
        
        # Quick test
        response = await client.generate_text(
            "What is 2+2? Answer in one word.",
            max_tokens=10
        )
        print(f"✓ Test generation: {response.strip()}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False


async def main():
    """Run all tests"""
    print("\n" + "="*80)
    print("OLLAMA LLM INTEGRATION TEST SUITE")
    print("="*80)
    
    results = {
        "Connection": await test_ollama_connection(),
        "Text Generation": await test_text_generation(),
        "JSON Generation": await test_json_generation(),
        "Chat": await test_chat(),
        "LLM Factory": await test_llm_factory(),
    }
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY")
    print("="*80)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nResult: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! Ollama is ready to use.")
        print("\nYou can now:")
        print("  1. Run: streamlit run app.py")
        print("  2. Or: python main.py")
        return 0
    else:
        print("\n⚠️ Some tests failed. See details above.")
        return 1


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)
