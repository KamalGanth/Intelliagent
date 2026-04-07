# 🧠 IntelliAgent

**Research-Grade Multi-Domain Adaptive AI Assistant**

A sophisticated multi-agent AI system featuring domain-aware reasoning, retrieval-augmented generation (RAG), knowledge graph intelligence, fact verification, and IEEE-format report generation.

---

## ✨ Features

- **🔬 Multi-Agent Architecture** — Research, Reasoning, Verification, and Synthesis agents work together in an orchestrated pipeline
- **🌍 Domain-Aware Processing** — Auto-detects and optimizes for 6 domains: Science, Medical, Legal, Technical, Business, General
- **📚 RAG System** — Retrieval-augmented generation with domain-specific configuration
- **🧩 Knowledge Graph** — Entity extraction, relationship reasoning, and path-based inference with Neo4j persistence
- **📊 Graph Visualization** — Interactive visualization and exploration of knowledge graph in the UI
- **✅ Fact Verification** — Multi-method verification layer (fact-checking, consistency, source credibility)
- **📄 Report Generation** — IEEE-compliant PDF and Word document export
- **💻 Web Interface** — Interactive Streamlit UI for queries and real-time analysis
- **⚙️ Async Processing** — High-performance asynchronous agent coordination
- **🗄️ Neo4j Integration** — Optional persistent knowledge graph storage (local or cloud)

---

## 📋 Requirements

- **Python** ≥ 3.9
- **Google Gemini API Key** (free tier available at [Google AI Studio](https://aistudio.google.com/app/apikey))
- **pip** (Python package manager)

---

## 🚀 Quick Start

### 1. Clone and Setup

```bash
# Clone or extract the project
cd Intelliagent

# Create a virtual environment (recommended)
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate
```

### 2. Configure API Keys

```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your GEMINI_API_KEY
# (get it from https://aistudio.google.com/app/apikey)
notepad .env   # or your preferred editor
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
# Quick setup check
python tests/test_setup.py

# Test Gemini API connection
python test_gemini.py
```

### 5. Run IntelliAgent

**Option A: Interactive Web UI (Recommended)**
```bash
streamlit run app.py
# Opens at http://localhost:8501
```

**Option B: Command-Line Demo**
```bash
python main.py
# Processes 3 example queries and displays results
```

---

## 🎯 Usage

### Web Interface (app.py)

1. Open http://localhost:8501
2. Select a **Domain** (or auto-detect)
3. Enter your query in the text area
4. Click **Submit**
5. View results across Research, Reasoning, Verification, and Synthesis tabs
6. **Download** reports as PDF or Word documents

### Programmatic Usage

```python
import asyncio
from main import IntelliAgent

async def example():
    config = {
        "model": {
            "provider": "gemini",
            "model_name": "gemini-2.5-flash",
            "temperature": 0.7,
            "max_tokens": 8192
        }
    }
    
    agent = IntelliAgent(config)
    result = await agent.process_query(
        query="Explain quantum entanglement",
        domain="science"  # or None for auto-detect
    )
    
    print(f"Response: {result['response']}")
    print(f"Confidence: {result['confidence']:.1%}")
    print(f"Time: {result['metadata']['processing_time']:.2f}s")

asyncio.run(example())
```

---

## 📁 Project Structure

```
Intelliagent/
├── app.py                    # Streamlit web UI
├── main.py                   # CLI demo & core IntelliAgent orchestrator
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variables template
├── README.md                 # This file
│
├── core/
│   ├── config.py             # Configuration models (Pydantic)
│   ├── agent_base.py         # Base classes: BaseAgent, Task, WorkflowOrchestrator
│   └── orchestrator.py       # Extended orchestration
│
├── agents/                   # The 4 specialized agents
│   ├── research_agent.py     # Gathers and synthesizes information
│   ├── reasoning_agent.py    # Applies multiple reasoning strategies
│   ├── verification_agent.py # Fact-checks and validates
│   └── synthesis_agent.py    # Produces final comprehensive response
│
├── rag/                      # Retrieval-Augmented Generation
│   ├── domain_classifier.py  # Classifies queries into 6 domains
│   └── retriever.py          # Domain-aware retriever & embedding engine
│
├── knowledge_graph/          # Knowledge graph & reasoning
│   └── graph.py              # KnowledgeGraph, builder, reasoner
│
├── utils/
│   ├── gemini_client.py      # Google Gemini API wrapper
│   └── document_generator.py # IEEE-format PDF/Word report generation
│
└── tests/
    └── test_setup.py         # Environment validation
```

---

## 🔧 Configuration

Edit `.env`:
```env
# Required
GEMINI_API_KEY=your_api_key_here

# Optional (defaults provided)
# MODEL_NAME=gemini-2.5-flash
# TEMPERATURE=0.7
# MAX_TOKENS=8192
```

Edit config in code:
```python
config = {
    "model": {
        "provider": "gemini",
        "model_name": "gemini-2.5-flash",  # or gemini-1.5-pro
        "temperature": 0.7,                 # 0.0-1.0
        "max_tokens": 8192
    },
    "rag": {
        "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
        "top_k": 5,
        "similarity_threshold": 0.7
    },
    "kg": {
        "max_depth": 3,
        "min_confidence": 0.6,
        "use_neo4j": true,
        "backend": "neo4j"
    },
    "verification": {
        "enable_fact_check": True,
        "confidence_threshold": 0.75
    }
}
```

### Neo4j Knowledge Graph (Optional)

Enable persistent knowledge graph with Neo4j:

```env
# .env
NEO4J_ENABLED=true
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=password
NEO4J_DATABASE=neo4j
```

**Features:**
- 🗄️ Persistent entity & relationship storage
- 📊 Interactive graph visualization in UI
- 🔍 Entity browsing & exploration
- 🚀 Neo4j local or cloud deployment

See [NEO4J_GUIDE.md](./NEO4J_GUIDE.md) for complete setup instructions.

---

## 📊 Processing Pipeline

When you submit a query, IntelliAgent processes it through 4 phases:

```
User Query
    ↓
1️⃣  RESEARCH AGENT
    • Auto-detects domain (Science, Medical, Legal, Technical, Business, General)
    • Gathers key findings via semantic search
    • Identifies credible sources
    • Returns: findings, sources, confidence
    ↓
2️⃣  REASONING AGENT
    • Applies multi-strategy reasoning
      - Deductive logic
      - Inductive patterns
      - Causal analysis
      - Analogical reasoning
    • Generates reasoning chain & conclusions
    ↓
3️⃣  VERIFICATION AGENT
    • Fact-checks all claims
    • Evaluates source credibility
    • Checks logical consistency
    • Returns: overall_score, verified status
    ↓
4️⃣  SYNTHESIS AGENT
    • Integrates all prior results
    • Generates final narrative response
    • Structures with conclusions & recommendations
    ↓
📄 DOCUMENT GENERATION
    • Produces IEEE-format PDF report
    • Produces Word document (.docx)
    ↓
📊 KNOWLEDGE GRAPH (Optional Neo4j)
    • Extracts entities & relationships
    • Persists to graph database
    • Enables cross-query reasoning
    ↓
User (UI or API response)
```

---

## 🧪 Testing

### Run Setup Check
```bash
python tests/test_setup.py
```

### Test Gemini API
```bash
python test_gemini.py
```

### Run Examples
```bash
python examples.py
```

---

## 🐛 Troubleshooting

### "GEMINI_API_KEY not found"
- Ensure `.env` file exists in project root
- Verify you added your API key to `.env`
- Run `python test_gemini.py` to test the connection

### "ModuleNotFoundError"
- Activate virtual environment: `.venv\Scripts\activate` (Windows) or `source .venv/bin/activate` (Unix)
- Reinstall dependencies: `pip install -r requirements.txt`

### "Streamlit not found"
- Make sure requirements installed: `pip install -r requirements.txt`
- Ensure venv is activated

### API Rate Limits
- Gemini free tier has rate limits. Space out requests or upgrade to paid tier
- Use `time.sleep()` between batch queries

---

## 📚 Domains Supported

| Domain | Keywords | Use Cases |
|--------|----------|-----------|
| **Science** | experiment, theory, hypothesis, research, study | Physics, Chemistry, Biology, Space |
| **Medical** | patient, diagnosis, treatment, symptom, disease | Healthcare, Medical research, Drugs |
| **Legal** | law, regulation, contract, liability, court | Legal analysis, Compliance, Policy |
| **Technical** | code, algorithm, system, architecture, implementation | Programming, Software design, DevOps |
| **Business** | revenue, market, strategy, customer, profit | Finance, Strategy, Startups, Sales |
| **General** | (default) | Any other topic |

---

## 📈 Performance Tips

- **Start with General domain** if unsure (auto-detect may misclassify)
- **Keep queries focused** — compound questions work better as separate queries
- **Custom domains** — specify domain explicitly for best results
- **Batch processing** — process multiple queries together for better throughput
- **Cache** — KG and RAG results are cached per session

---

## 🔐 Privacy & Security

- **Local processing** — All agent computations happen locally
- **API calls** — Only your queries are sent to Google Gemini API
- **Session data** — Stored in app memory; cleared on restart
- **.env file** — Never commit `.env` to version control (added to `.gitignore`)

---

## 🚧 Known Limitations (MVP)

- Embeddings are placeholder (use random vectors) — can integrate real sentence-transformers
- Knowledge graph extraction is stubbed — can add NLP-based entity extraction
- No persistent database — session ends on restart
- Limited to Gemini API — can add other LLM providers
- No authentication for web UI — intended for local/internal use

---

## 🚀 Next Steps (Future Enhancements)

- [ ] Add persistent Neo4j database for knowledge graph
- [ ] Integrate real embedding model (sentence-transformers)
- [ ] Add support for Claude, GPT, and other LLM providers
- [ ] Implement document upload & indexing (PDFs, websites)
- [ ] Add user authentication and multi-user support
- [ ] Deploy as Docker container
- [ ] Add API endpoints (FastAPI/Flask)
- [ ] Implement streaming responses
- [ ] Add conversation memory management
- [ ] Custom model fine-tuning

---

## 📝 Examples

### Example 1: Science Query
```
Query: Explain quantum entanglement
Domain: Science (auto-detected)
Result: 4-phase analysis with quantum mechanics terminology, verified sources
```

### Example 2: Medical Query
```
Query: What are symptoms of diabetes?
Domain: Medical (auto-detected)
Result: Credibility-weighted sources, fact-checked claims, medical evidence
```

### Example 3: How to export reports
```
1. Ask a question on the UI
2. Click "View Detailed Analysis" → "Download Research Report"
3. Choose PDF or Word format
4. Get IEEE-formatted academic paper
```

---

## 🤝 Contributing

Contributions welcome! Key areas:

- Integrate real embeddings → Replace `EmbeddingEngine` placeholder
- Add Neo4j database → Persist KG and cache results
- More LLM providers → Extend beyond Gemini
- Better error handling → Add structured logging & retries
- Tests & CI/CD → GitHub Actions workflows

---

## 📄 License

[Specify your license - e.g., MIT, Apache 2.0, etc.]

---

## 👨‍💻 Author

Built as a Final Year Project for **Research-Grade Multi-Domain AI Enhancement**.

---

## 📧 Support

For issues:
1. Check `.env` configuration
2. Run `python test_gemini.py` to validate API
3. Review error messages in terminal
4. Check GitHub Issues (if applicable)

---

**Happy researching! 🚀**
