# Ollama Quick Reference

## Installation

```bash
# Windows/Mac/Linux
# Download from: https://ollama.ai

# Verify installation
ollama --version
```

## Essential Commands

### List Available Models
```bash
ollama list
```

### Pull a Model
```bash
# Recommended (5GB, fast)
ollama pull mistral

# Alternative options
ollama pull neural-chat      # 4GB, chat-optimized
ollama pull llama2           # 4GB, general purpose  
ollama pull dolphin-mixtral  # 26GB, advanced reasoning
```

### Start Ollama Server
```bash
# Start the API server (runs on localhost:11434)
ollama serve

# Keep this terminal running while using the app
```

### Run Model Directly
```bash
# Interactive chat with a model
ollama run mistral

# Type your prompt and press Enter
# Type 'exit' to quit
```

### Delete/Remove Model
```bash
ollama rm mistral    # Remove model to free space
ollama rm -a    # Remove all models
```

## Environment Variables

### In `.env` file
```bash
# Activate Ollama provider
LLM_PROVIDER=ollama

# Specify which model to use
OLLAMA_MODEL=mistral

# Ollama server URL (default: localhost:11434)
OLLAMA_BASE_URL=http://localhost:11434
```

## Python Integration

```python
# Use in your Python code (automatic via LLM Factory)
from utils.llm_factory import get_llm_client

client = get_llm_client()  # Returns Ollama or Gemini based on env

# Generate text
response = await client.generate_text("Your prompt here")

# Generate JSON
json_response = await client.generate_json("Your prompt here")

# Chat
messages = [{"role": "user", "content": "Hello"}]
response = await client.chat(messages)
```

## Common Issues & Solutions

### "Could not connect to Ollama"
```bash
# Terminal 1: Start Ollama server
ollama serve

# Terminal 2: Your app should now connect
python main.py
# or
streamlit run app.py
```

### "Model not found"
```bash
# List what you have
ollama list

# Pull the model
ollama pull mistral
```

### Slow Responses / OutOfMemory
```bash
# Close other apps
# Or use smaller model:
ollama pull mistal      # 5GB (fast)
# Instead of:
ollama pull dolphin-mixtral  # 26GB (slow on low RAM)
```

### Free Up Disk Space
```bash
# See model sizes
ollama list

# Remove unused models
ollama rm dolphin-mixtral
```

## Performance Tuning

```python
# In your code:
# Lower temperature = more consistent
client = get_ollama_client()
await client.generate_text(
    prompt="...",
    temperature=0.3,      # Lower = more deterministic
    max_tokens=500        # Shorter = faster
)
```

## Model Capabilities

| Model | Speed | Quality | Size | Best For |
|-------|-------|---------|------|----------|
| mistral | 🚀🚀🚀 | ⭐⭐⭐⭐ | 5GB | Balanced (default) |
| neural-chat | 🚀🚀🚀 | ⭐⭐⭐ | 4GB | Chat/conversation |
| llama2 | 🚀🚀 | ⭐⭐⭐⭐ | 4GB | General purpose |
| dolphin-mixtral | 🚀 | ⭐⭐⭐⭐⭐ | 26GB | Complex reasoning |

## Testing

```bash
# Comprehensive test suite
python test_ollama.py

# Individual tests
python -c "
import asyncio
from utils.ollama_client import OllamaClient

async def test():
    client = OllamaClient()
    response = await client.generate_text('Hello!')
    print(response)

asyncio.run(test())
"
```

## API Endpoints (Advanced)

```bash
# These are called internally, but you can also use directly

# Generate endpoint
curl http://localhost:11434/api/generate \
  -d '{
    \"model\": \"mistral\",
    \"prompt\": \"Hello!\"
  }'

# Chat endpoint  
curl http://localhost:11434/api/chat \
  -d '{
    \"model\": \"mistral\",
    \"messages\": [{\"role\": \"user\", \"content\": \"Hi\"}]
  }'

# List available models
curl http://localhost:11434/api/tags
```

## System Requirements

- **Minimum**: 8GB RAM, 10GB disk
- **Recommended**: 16GB+ RAM, 20GB disk
- **GPU**: CUDA/Metal support for faster inference

## Keeping Models Updated

```bash
# Check for updates
ollama pull mistral  # Re-pull to get latest version

# Or update Ollama itself
# Download latest from https://ollama.ai
```

## Multi-Model Usage

```bash
# Terminal 1: Start Ollama
ollama serve

# Terminal 2: Also start Ollama (different models)
ollama serve --model neural-chat

# Both will work simultaneously if hardware allows
```

## Cleanup

```bash
# Remove unused models
ollama rm mistral
ollama rm llama2

# Clean all
ollama rm -a

# Then reinstall as needed
ollama pull mistral
```

---

**Quick Start Summary:**
1. `ollama pull mistral` (one time, 5GB download)
2. `ollama serve` (keep running)
3. `streamlit run app.py` (in new terminal)
4. Done! 🎉
