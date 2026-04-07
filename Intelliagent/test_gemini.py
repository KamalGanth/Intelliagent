import asyncio
from utils.gemini_client import get_gemini_client
from dotenv import load_dotenv

load_dotenv()


async def test_gemini():
    print("Testing Gemini API Integration...\n")

    try:
        client = get_gemini_client()
        print("✓ Gemini client initialized")

        # Test 1: Simple text generation
        print("\n--- Test 1: Text Generation ---")
        response = await client.generate_text(
            "Explain quantum computing in one sentence.",
            temperature=0.7
        )
        print(f"Response: {response}")

        # Test 2: JSON generation
        print("\n--- Test 2: JSON Generation ---")
        json_response = await client.generate_json(
            "List 3 benefits of AI in healthcare with confidence scores.",
            temperature=0.7
        )
        print(f"JSON Response: {json_response}")

        # Test 3: Chat
        print("\n--- Test 3: Chat ---")
        messages = [
            {"role": "user", "content": "What is machine learning?"}
        ]
        chat_response = await client.chat(messages, temperature=0.7)
        print(f"Chat Response: {chat_response[:200]}...")

        print("\n✓ All tests passed!")

    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("Make sure GEMINI_API_KEY is set in .env file")


if __name__ == "__main__":
    asyncio.run(test_gemini())