# Ollama LLM Setup Guide

This project now supports **Ollama** - a free, local LLM that works without API keys and doesn't have quota limits.

## Quick Start

### 1. Install Ollama
Download and install from: **https://ollama.ai**

### 2. Pull a Model
Open your terminal/command prompt and run:

```bash
# Recommended: Mistral (fast, good reasoning, 5GB)
ollama pull mistral

# Or alternative models:
ollama pull neural-chat    # Optimized for chat (4GB)
ollama pull llama2         # Robust general purpose (4GB)
ollama pull dolphin-mixtral # Advanced reasoning (26GB)
```

### 3. Start Ollama Server
```bash
ollama serve
```
This starts the Ollama API server on `http://localhost:11434`

### 4. Configure Your Project
Your `.env` file is already configured to use Ollama by default:

```dotenv
LLM_PROVIDER=ollama
OLLAMA_MODEL=mistral
OLLAMA_BASE_URL=http://localhost:11434
```

### 5. Run Your Application
```bash
# Streamlit app
streamlit run app.py

# Or main application
python main.py
```

## Switching Between Providers

The project automatically uses whichever provider is configured:

### Use Ollama (Local, Recommended)
```bash
# In .env
LLM_PROVIDER=ollama
OLLAMA_MODEL=mistral
```

### Use Gemini (Cloud, Requires API Key)
```bash
# In .env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## Model Recommendations

| Model | Speed | Quality | Size | Use Case |
|-------|-------|---------|------|----------|
| **mistral** | ⚡⚡⚡ | ⭐⭐⭐⭐ | 5GB | Default, balanced ✓ |
| neural-chat | ⚡⚡⚡ | ⭐⭐⭐ | 4GB | Chat optimized |
| llama2 | ⚡⚡ | ⭐⭐⭐⭐ | 4GB | General purpose |
| dolphin-mixtral | ⚡ | ⭐⭐⭐⭐⭐ | 26GB | Complex reasoning |

## Troubleshooting

### "Cannot connect to Ollama at http://localhost:11434"
- Ensure Ollama server is running: `ollama serve`
- Check firewall isn't blocking port 11434
- On Windows, restart terminal if needed

### Slow responses
- Ensure model is pulled: `ollama list`
- Close other RAM-intensive applications
- Try a smaller model (mistral < neural-chat < dolphin-mixtral)

### Timeout errors
- Generation is taking too long (default 5 minute timeout)
- Try a smaller model
- Check system resources

## Architecture

```
Your App
    ↓
LLM Factory (utils/llm_factory.py)
    ├→ Ollama Provider (utils/ollama_client.py)
    │    └→ HTTP requests to Ollama server
    └→ Gemini Provider (utils/gemini_client.py)
         └→ Google Generative AI API
```

All agents use the factory automatically - the provider is transparent to them.

## Benefits of Ollama

✅ **No API Keys** - Works offline  
✅ **No Rate Limits** - Full quota control  
✅ **No Costs** - Completely free  
✅ **Privacy** - Data stays on your machine  
✅ **Fast** - Run locally for quick responses  

## Notes

- First model download takes time (5-30GB depending on model)
- Subsequent runs use cached model
- Requires decent GPU or CPU (16GB+ RAM recommended)
- Can run multiple models simultaneously with `ollama serve` in different terminals
