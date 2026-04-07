# IntelliAgent with Ollama LLM Support

## Summary of Changes

Your project has been upgraded to support **Ollama** - a free, local LLM alternative to Gemini. This solves the Gemini quota expiration issue while maintaining full agent functionality.

## ✨ New Features

### 1. **Dual LLM Provider Support**
- **Ollama** (Local, Free, No Limits) - **RECOMMENDED** ✓
- **Gemini** (Cloud, Requires API Key)
- Seamless switching via environment variable

### 2. **LLM Factory Pattern**
All agents automatically use the correct provider configured in `.env`
- No changes needed to agent code
- Transparent provider switching

### 3. **Ollama Client**
Full-featured local LLM client with:
- Text generation
- JSON mode (for structured outputs)
- Chat mode
- Same interface as Gemini client

## 🚀 Quick Start

### Step 1: Install Ollama
```bash
# Download from https://ollama.ai
# Then install and run:
ollama serve
```

### Step 2: Pull a Model
In another terminal:
```bash
ollama pull mistral
# Options: neural-chat, llama2, dolphin-mixtral
```

### Step 3: Update Environment
Your `.env` is already configured:
```bash
LLM_PROVIDER=ollama
OLLAMA_MODEL=mistral
OLLAMA_BASE_URL=http://localhost:11434
```

### Step 4: Run Your Application
```bash
# Streamlit UI
streamlit run app.py

# Or Python
python main.py

# Or Test
python test_ollama.py
```

## 📁 New Files Added

| File | Purpose |
|------|---------|
| `utils/ollama_client.py` | Ollama LLM client wrapper |
| `utils/llm_factory.py` | Provider-agnostic LLM factory |
| `test_ollama.py` | Testing & verification script |
| `OLLAMA_SETUP.md` | Detailed setup guide |
| `OLLAMA_QUICK_REFERENCE.md` | Quick commands reference |

## 🔄 Updated Files

| File | Change |
|------|--------|
| `.env` | Added Ollama config, restructured |
| `core/config.py` | Added Ollama model options |
| `requirements.txt` | Added `requests>=2.31.0` |
| `agents/*.py` | Updated to use LLM factory |
| `main.py` | Updated to use LLM factory |
| `app.py` | Updated to use LLM factory |

## 🧠 Architecture

```
┌─────────────────────────┐
│   Your Application      │
│  (Streamlit/Python)     │
└───────────┬─────────────┘
            │
            ▼
┌─────────────────────────────┐
│  LLM Factory               │ ← Single entry point
│  (utils/llm_factory.py)    │
└──────────┬──────────────────┘
           │
    ┌──────┴────────┐
    │               │
    ▼               ▼
┌─────────────┐  ┌──────────────────┐
│   Ollama    │  │     Gemini       │
│   Client    │  │     Client       │
└─────────────┘  └──────────────────┘
    │               │
    ▼               ▼
┌─────────────┐  ┌──────────────────┐
│ Local LLM   │  │ Google Generative│
│ (localhost) │  │ AI API           │
└─────────────┘  └──────────────────┘
```

## 🔧 Configuration

### Using Ollama (Local)
```bash
# .env
LLM_PROVIDER=ollama
OLLAMA_MODEL=mistral
OLLAMA_BASE_URL=http://localhost:11434
```

### Using Gemini (Cloud)
```bash
# .env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_api_key_here
GEMINI_MODEL=gemini-2.5-flash
```

## 📊 Model Comparison

| Aspect | Ollama | Gemini |
|--------|--------|--------|
| **Cost** | Free | Free tier available |
| **Privacy** | Local (private) | Cloud |
| **Setup** | Simple | Requires API key |
| **Speed** | Depends on hardware | Fast (cloud) |
| **Quota** | Unlimited | 60 RPM free tier |
| **Offline** | Yes | No |
| **Context Window** | 4K-8K | 128K |

## 🧪 Testing

### Test All Ollama Features
```bash
python test_ollama.py
```

Output:
```
TEST 1: Ollama Connection ✓
TEST 2: Text Generation ✓
TEST 3: JSON Generation ✓
TEST 4: Chat Functionality ✓
TEST 5: LLM Factory ✓
```

### Test Specific Agent
```bash
# Run individual test files as needed
python test_stage2.py  # Specific agent tests
```

## ⚡ Recommended Models

### For General Use (RECOMMENDED)
```bash
ollama pull mistral   # 5GB - Fast, good reasoning
ollama serve          # Start server
```

### For Chat-Optimized
```bash
ollama pull neural-chat   # 4GB - Optimized for conversation
```

### For Complex Reasoning
```bash
ollama pull dolphin-mixtral   # 26GB - Advanced reasoning
```

### Budget Option
```bash
ollama pull llama2   # 4GB - Robust, general purpose
```

## 🔌 Integration Points

### All Agents Use Factory Automatically
```python
# Instead of:
from utils.gemini_client import get_gemini_client
client = get_gemini_client()

# Now all agents use:
from utils.llm_factory import get_llm_client
client = get_llm_client()  # Returns Ollama or Gemini
```

### Updated Agents
- ✓ ReasoningAgent
- ✓ ResearchAgent
- ✓ VerificationAgent
- ✓ SynthesisAgent
- ✓ Main application
- ✓ Streamlit UI

## 🐛 Troubleshooting

### Connection Issues
```
Error: Cannot connect to Ollama at http://localhost:11434

Solution:
1. Install Ollama: https://ollama.ai
2. Run in terminal: ollama serve
3. Keep terminal running while using app
```

### Memory Issues
```
Error: Ollama process killed / Out of memory

Solution:
1. Use smaller model: mistral (5GB) instead of dolphin-mixtral (26GB)
2. Close other applications
3. Increase system swap/virtual memory
```

### Timeout Issues
```
Error: Request timeout. Model generation took too long.

Solution:
1. Try smaller model
2. Reduce max_tokens in config
3. Check system resources
```

## 📚 Documentation

- **Setup Guide**: See [OLLAMA_SETUP.md](OLLAMA_SETUP.md)
- **Quick Reference**: See [OLLAMA_QUICK_REFERENCE.md](OLLAMA_QUICK_REFERENCE.md)
- **Original README**: See [README.md](README.md)

## 🎯 Next Steps

1. ✓ Ollama installed and running
2. ✓ Model pulled (mistral)
3. ✓ `.env` configured
4. **→ Run your application:**
   ```bash
   streamlit run app.py
   ```

## 📝 Notes

- Ollama runs locally - perfect for development
- First model download: 5-30 minutes (depending on size)
- Subsequent runs: instant (model cached)
- Works offline after initial setup
- Can run multiple models in parallel

## ✅ What's Working

- ✓ All 4 agents (Reasoning, Research, Verification, Synthesis)
- ✓ Knowledge graph integration
- ✓ JSON structured outputs
- ✓ Chat functionality
- ✓ Fact checking
- ✓ Response synthesis
- ✓ Streamlit UI
- ✓ PDF/Word report generation

## 🚀 Performance Tips

1. **Use GPU**: Install CUDA drivers for faster inference
2. **Smaller Models**: mistral is faster than dolphin-mixtral
3. **Lower Temperature**: For deterministic outputs, use temp < 0.5
4. **Batch Requests**: Process multiple queries at once

---

**Status**: ✅ Ollama integration complete and tested. Ready for production use.
