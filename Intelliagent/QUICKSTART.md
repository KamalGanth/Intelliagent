# 🚀 QuickStart Guide — IntelliAgent MVP

Get IntelliAgent running in **5 minutes**.

---

## ⚡ Fastest Setup (Automated)

### 1. Run Setup Script
```bash
python setup.py
```

This will:
- ✅ Verify Python 3.9+
- ✅ Create `.env` file
- ✅ Install all dependencies
- ✅ Run validation tests

**That's it!** Then jump to step 3 below.

---

## 🔧 Manual Setup (If Preferred)

### 1. Create Environment File
```bash
# Copy template
cp .env.example .env

# Edit and add your Gemini API key
notepad .env   # Windows
# or
nano .env      # macOS/Linux
```

**Need an API key?** Get free one here: https://aistudio.google.com/app/apikey

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Verify Installation
```bash
python tests/test_setup.py
python test_gemini.py
```

---

## 🏃 Running IntelliAgent

### Option 1: **Web UI** (Recommended for MVP)
```bash
streamlit run app.py
```
- Opens at `http://localhost:8501`
- Interactive query interface
- Download PDF/Word reports
- Real-time agent status

### Option 2: **CLI Demo**
```bash
python main.py
```
- Processes 3 example queries
- Prints structured results

### Option 3: **Python API**
```python
import asyncio
from main import IntelliAgent

async def example():
    agent = IntelliAgent({"model": {"provider": "gemini"}})
    result = await agent.process_query("Explain quantum computing")
    print(result['response'])

asyncio.run(example())
```

---

## 📋 MVP Checklist

- [ ] Python 3.9+ installed
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file created with `GEMINI_API_KEY`
- [ ] `test_gemini.py` passes
- [ ] Streamlit running without errors

---

## 🎯 Your First Query

When you run `streamlit run app.py`:

1. **Select Domain**: Auto-detect or choose (Science, Medical, Legal, etc.)
2. **Enter Query**: Something like "What is machine learning?"
3. **Submit**: Click the button or press Ctrl+Enter
4. **Watch**: See the 4-phase pipeline run:
   - 🔬 **Research** — gathers findings
   - 🧠 **Reasoning** — applies logic
   - ✅ **Verification** — fact-checks
   - 📝 **Synthesis** — final report
5. **Download**: Get PDF or Word report in IEEE format

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY not found"
```bash
# Make sure .env exists and has valid key
cat .env

# Should see:
# GEMINI_API_KEY=your_actual_key_here
```

### "ModuleNotFoundError"
```bash
# Reinstall requirements
pip install --upgrade -r requirements.txt

# Or create fresh venv
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### "Port 8501 already in use"
```bash
# Use different port
streamlit run app.py --server.port 8502
```

### Slow performance
- First run downloads models (~500MB) — be patient
- Free API tier has rate limits
- Upgrade Gemini plan if hitting limits

---

## ✨ What to Try

### Example 1: Science Question
```
Query: "Explain black holes"
Domain: Auto-detect → Science
Time: ~5-10s
```

### Example 2: Medical Question
```
Query: "What are symptoms of diabetes?"
Domain: Auto-detect → Medical
Time: ~5-10s
```

### Example 3: Technical Question
```
Query: "How do neural networks work?"
Domain: Auto-detect → Technical
Time: ~5-10s
```

Each query generates a full 4-phase analysis with downloadable IEEE-format report.

---

## 📊 Under the Hood

Query processing pipeline:

```
Your Query
    ↓
Domain Classifier (auto-detects topic)
    ↓
Research Agent → RAG + Gemini
    ↓
Reasoning Agent → Multi-strategy reasoning
    ↓
Verification Agent → Fact-checking
    ↓
Synthesis Agent → Final response
    ↓
IEEEDocumentGenerator → PDF/Word export
    ↓
You get: Response + Report
```

All phases run with progress tracking and confidence scores.

---

## 🚀 Next Steps (Post-MVP)

- Add custom documents (PDF upload)
- Integrate with Neo4j for persistent KG
- Use real embedding models
- Deploy with Docker
- Add user authentication
- Integrate other LLMs (Claude, GPT, etc.)

---

## 💬 Need Help?

1. **Check logs**: Look at terminal output for error messages
2. **Test API**: Run `python test_gemini.py`
3. **Review README**: Detailed docs in `README.md`
4. **Inspect config**: Check `core/config.py` for defaults

---

## 🎉 MVP Ready!

You now have a research-grade AI assistant! Enjoy exploring, and feel free to experiment with different queries and domains.

**Pro tip:** Try multi-domain queries like "Legal aspects of AI in healthcare" to see the system handle complexity.

Happy researching! 🔬📚🚀
