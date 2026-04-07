## Neo4j Knowledge Graph Integration Guide

IntelliAgent now supports persistent knowledge graph storage and visualization using **Neo4j**! This guide walks you through setup and usage.

### What is Neo4j?

[Neo4j](https://neo4j.com/) is a powerful graph database that stores interconnected data as nodes (entities) and relationships (edges). It's perfect for:
- Storing complex knowledge relationships
- Quick graph traversals and path finding
- Visualizing entity connections
- Building intelligent reasoning systems

### Installation

#### Option 1: Local Neo4j (Recommended for Development)

**Windows:**
1. Download Neo4j Desktop from https://neo4j.com/download/
2. Install and launch Neo4j Desktop
3. Create a new project and database
4. Note the connection details (default: `bolt://localhost:7687`)
5. Set default password (default username: `neo4j`)

**Linux/Mac:**
```bash
# Using Docker (recommended)
docker run -p 7474:7474 -p 7687:7687 -e NEO4J_AUTH=neo4j/password neo4j:latest

# Or using Homebrew (Mac)
brew install neo4j
neo4j start
```

#### Option 2: Neo4j Cloud (Production)

1. Go to https://console.neo4j.io/
2. Create a free or paid instance
3. Get your connection URI and credentials

### Configuration

Add to your `.env` file:

```env
# Enable Neo4j backend
NEO4J_ENABLED=true

# Connection details
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_password
NEO4J_DATABASE=neo4j
```

### Running IntelliAgent with Neo4j

```bash
# Activate virtual environment
.venv\Scripts\activate

# Run the app
python -m streamlit run app.py
```

The app will:
- ✅ Detect Neo4j connection automatically
- ✅ Create entities and relationships from queries
- ✅ Persist knowledge across sessions
- ✅ Display interactive graph visualization

### Features

#### 1. **Automatic Entity Extraction**
IntelliAgent extracts key concepts from research and stores them:
- Concepts (Machine Learning, Quantum Computing, etc.)
- Relationships (part_of, is_a, causes, relates_to, etc.)
- Confidence scores for each relationship

#### 2. **Knowledge Graph Visualization**
Access the **Knowledge Graph** page in the sidebar to:
- 📊 View interactive graph visualization
- 📍 Browse individual entities
- 🔗 Explore relationships
- 📈 See graph statistics

#### 3. **Persistent Storage**
All extracted knowledge persists in Neo4j:
- Survives application restarts
- Accumulates across multiple queries
- Enables pattern detection over time

#### 4. **Advanced Queries**
The knowledge graph supports:
- Path finding between concepts
- Pattern matching
- Multi-hop reasoning
- Type-based filtering

### Example: How It Works

1. **User Query**: "What is machine learning?"

2. **Processing**:
   - Research Agent extracts key concepts
   - Entities created: "Machine Learning", "AI", "Neural Networks"
   - Relationships created: "Machine Learning is_a AI"

3. **Storage**:
   - Data persisted in Neo4j database
   - Graph updated with new knowledge

4. **Visualization**:
   - Knowledge Graph page shows updated network
   - User can explore connections

### Database Browser

Access Neo4j Browser to inspect your knowledge graph:
- **Local**: http://localhost:7474
- **Cloud**: Check your instance dashboard
- **Query**: `MATCH (n) RETURN n LIMIT 25`

### Performance Tips

1. **Batch Processing**: Process multiple queries to build richer graphs
2. **Regular Cleanup**: Periodically clear old data if needed:
   ```python
   backend.clear_graph()
   ```
3. **Indexing**: Neo4j automatically indexes nodes for fast queries
4. **Limits**: Visualization limits to 100 entities for performance

### Troubleshooting

**Connection Failed**
- Verify Neo4j is running: `neo4j status`
- Check credentials in `.env`
- Ensure URI format is correct: `bolt://localhost:7687`

**Empty Knowledge Graph**
- Process some queries first (knowledge is extracted on-demand)
- Check `LOG_LEVEL=DEBUG` for extraction details

**Slow Visualization**
- Reduce node limit in app.py
- Clear old data periodically
- Consider Neo4j cloud for production

### Fallback to In-Memory

If Neo4j is unavailable:
- ✅ App still works with in-memory graph
- ✅ Data not persisted between sessions
- ⚠️ Set `NEO4J_ENABLED=false` in config

### Next Steps

- [Neo4j Documentation](https://neo4j.com/developer/)
- [Cypher Query Language](https://neo4j.com/developer/cypher/)
- [Graph Database Concepts](https://neo4j.com/developer/graph-database/)
