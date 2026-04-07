"""
IntelliAgent Main Application
Orchestrates all components for research-grade AI assistance
"""

import asyncio
from typing import Dict, Any, Optional, List
from datetime import datetime
import json
import sys
import logging

# Handle Windows asyncio policy
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from core.config import IntelliAgentConfig
from agents.reasoning_agent import ReasoningAgent
from agents.research_agent import ResearchAgent
from agents.verification_agent import VerificationAgent
from agents.synthesis_agent import SynthesisAgent
from utils.llm_factory import get_llm_client
from knowledge_graph.neo4j_backend import Neo4jBackend
from knowledge_graph.graph import KnowledgeGraph

logger = logging.getLogger(__name__)


class IntelliAgent:
    """
    Main IntelliAgent system integrating all components
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config

        # Initialize LLM client (Gemini or Ollama based on LLM_PROVIDER env var)
        self.llm_client = get_llm_client(
            model_name=config.get("model", {}).get("model_name")
        )

        # Initialize Neo4j backend for knowledge graph
        self.neo4j_backend = self._initialize_neo4j(config)

        # Initialize Knowledge Graph
        kg_config = config.get("knowledge_graph", {})
        self.knowledge_graph = KnowledgeGraph(kg_config, neo4j_backend=self.neo4j_backend)

        # Initialize agents
        self.agents = {}
        self._initialize_agents()

        # Session management
        self.sessions = {}
        self.query_history = []

        print("✓ IntelliAgent initialized successfully")
        model_name = config.get("model", {}).get("model_name", "mistral")
        provider = config.get("model", {}).get("provider", "ollama")
        print(f"✓ Using {provider} model: {model_name}")
        if self.neo4j_backend and self.neo4j_backend.driver:
            print(f"✓ Neo4j knowledge graph connected")

    def _initialize_neo4j(self, config: Dict[str, Any]) -> Optional[Neo4jBackend]:
        """Initialize Neo4j backend if available"""
        neo4j_config = config.get("neo4j", {})
        if not neo4j_config or not config.get("knowledge_graph", {}).get("use_neo4j", True):
            logger.info("Neo4j disabled or not configured")
            return None
        
        try:
            backend = Neo4jBackend(
                uri=neo4j_config.get("uri", "bolt://localhost:7687"),
                username=neo4j_config.get("username", "neo4j"),
                password=neo4j_config.get("password", "password"),
                database=neo4j_config.get("database", "neo4j")
            )
            if backend.connect():
                return backend
            return None
        except Exception as e:
            logger.warning(f"Failed to initialize Neo4j: {e}")
            return None

    def _initialize_agents(self):
        """Initialize all specialized agents"""
        agent_config = self.config.get("agents", {})

        self.agents = {
            "reasoning": ReasoningAgent("reasoning_agent", agent_config),
            "research": ResearchAgent("research_agent", agent_config),
            "verification": VerificationAgent("verification_agent", agent_config),
            "synthesis": SynthesisAgent("synthesis_agent", agent_config),
        }

        print(f"✓ Initialized {len(self.agents)} specialized agents")

    async def process_query(self,
                            query: str,
                            session_id: Optional[str] = None,
                            domain: Optional[str] = None,
                            options: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Main entry point for processing queries
        """

        start_time = datetime.now()

        # Create session if needed
        if not session_id:
            session_id = f"session_{datetime.now().timestamp()}"

        if session_id not in self.sessions:
            self.sessions[session_id] = {
                "created_at": datetime.now(),
                "queries": [],
                "context": {}
            }

        session = self.sessions[session_id]

        print(f"\n{'=' * 60}")
        print(f"Processing Query: {query}")
        print(f"Session: {session_id}")
        print(f"{'=' * 60}\n")

        # Phase 1: Research
        print("Phase 1: Research Agent")
        from core.agent_base import Task, TaskStatus
        research_task = Task(
            task_id="research_1",
            description=query,
            metadata={"domain": domain, "query": query}
        )
        research_results = await self.agents["research"].process(research_task)
        print(f"  ✓ Research complete (confidence: {research_results.get('confidence', 0):.2f})")

        # Phase 2: Reasoning
        print("\nPhase 2: Reasoning Agent")
        reasoning_task = Task(
            task_id="reasoning_1",
            description=f"Analyze: {query}",
            metadata={"query": query}
        )
        reasoning_task.result = research_results
        reasoning_results = await self.agents["reasoning"].process(reasoning_task)
        print(f"  ✓ Reasoning complete")

        # Phase 3: Verification
        print("\nPhase 3: Verification Agent")
        verification_task = Task(
            task_id="verification_1",
            description="Verify findings",
            metadata={"content": reasoning_results}
        )
        verification_task.result = reasoning_results
        verification_results = await self.agents["verification"].process(verification_task)
        print(f"  ✓ Verification complete (score: {verification_results.get('overall_score', 0):.2f})")

        # Phase 4: Synthesis
        print("\nPhase 4: Synthesis Agent")
        synthesis_task = Task(
            task_id="synthesis_1",
            description="Synthesize final response",
            metadata={
                "research": research_results,
                "reasoning": reasoning_results,
                "verification": verification_results
            }
        )
        final_response = await self.agents["synthesis"].process(synthesis_task)
        print(f"  ✓ Synthesis complete")

        # Calculate processing time
        processing_time = (datetime.now() - start_time).total_seconds()

        # Compile comprehensive result
        result = {
            "query": query,
            "session_id": session_id,
            "response": final_response.get("response", ""),
            "confidence": final_response.get("confidence", 0),
            "domain": domain or "general",
            "metadata": {
                "processing_time": processing_time,
                "timestamp": datetime.now().isoformat()
            },
            "research": research_results,
            "reasoning": reasoning_results,
            "verification": verification_results,
            "synthesis": final_response
        }

        # Persist extracted knowledge to the Knowledge Graph (entities + simple relations)
        try:
            kg = getattr(self, "knowledge_graph", None)
            if kg and isinstance(research_results, dict):
                kge = research_results.get("knowledge_graph_entities") or research_results.get("entities")
                if kge and isinstance(kge, list):
                    for idx, item in enumerate(kge):
                        # support both dict and simple string formats
                        if isinstance(item, str):
                            eid = f"e_{len(kg.entities) + 1}"
                            entity = None
                            from knowledge_graph.graph import Entity
                            entity = Entity(entity_id=eid, name=item, entity_type="concept", properties={})
                            kg.add_entity(entity)
                        elif isinstance(item, dict):
                            name = item.get("entity") or item.get("name") or item.get("label")
                            etype = item.get("type") or item.get("entity_type") or "concept"
                            props = item.get("properties") or {}
                            eid = item.get("entity_id") or f"e_{len(kg.entities) + 1}"
                            from knowledge_graph.graph import Entity
                            entity = Entity(entity_id=eid, name=name, entity_type=etype, properties=props)
                            kg.add_entity(entity)

                    # Optionally create simple relations if provided
                    relations = research_results.get("knowledge_graph_relations") or research_results.get("relations")
                    if relations and isinstance(relations, list):
                        from knowledge_graph.graph import Relation, RelationType
                        for ridx, rel in enumerate(relations):
                            # expected format: {"source":"NameA","target":"NameB","type":"relates_to"}
                            if isinstance(rel, dict):
                                src = rel.get("source")
                                tgt = rel.get("target")
                                rtype = rel.get("type") or rel.get("relation_type") or "relates_to"
                                # find entities by name
                                src_e = kg.find_entity(src) if src else None
                                tgt_e = kg.find_entity(tgt) if tgt else None
                                if src_e and tgt_e:
                                    rid = rel.get("relation_id") or f"r_{len(kg.relations) + 1}"
                                    try:
                                        rtype_enum = RelationType(rtype) if rtype in RelationType._value2member_map_ else RelationType.RELATES_TO
                                    except Exception:
                                        rtype_enum = RelationType.RELATES_TO
                                    relation = Relation(relation_id=rid, source=src_e, target=tgt_e, relation_type=rtype_enum, properties=rel.get("properties", {}), confidence=rel.get("confidence", 1.0))
                                    kg.add_relation(relation)
        except Exception as e:
            print(f"Warning: failed to persist to knowledge graph: {e}")

        # Update session
        session["queries"].append({
            "query": query,
            "result": result,
            "timestamp": datetime.now()
        })

        # Add to history
        self.query_history.append(result)

        print(f"\n{'=' * 60}")
        print(f"✓ Processing Complete ({processing_time:.2f}s)")
        print(f"✓ Confidence: {result['confidence']:.2f}")
        print(f"{'=' * 60}\n")

        return result

    def get_statistics(self) -> Dict[str, Any]:
        """Get system statistics"""
        return {
            "total_queries": len(self.query_history),
            "active_sessions": len(self.sessions),
            "avg_processing_time": sum(
                q["metadata"]["processing_time"]
                for q in self.query_history
            ) / len(self.query_history) if self.query_history else 0,
        }


async def main():
    """Main application entry point"""

    print("\n" + "=" * 80)
    print(" " * 20 + "IntelliAgent v1.0")
    print(" " * 10 + "Research-Grade Multi-Domain Adaptive AI Assistant")
    print("=" * 80)
    print()

    # Configuration for Gemini 2.5
    config = {
        "model": {
            "provider": "gemini",
            "model_name": "gemini-2.5-flash",
            "temperature": 0.7,
            "max_tokens": 8192
        },
        "rag": {
            "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
            "top_k": 5,
            "similarity_threshold": 0.7
        },
        "kg": {
            "max_depth": 3,
            "min_confidence": 0.6
        },
        "verification": {
            "enable_fact_check": True,
            "confidence_threshold": 0.75
        }
    }

    # Initialize IntelliAgent
    print("Initializing IntelliAgent...")
    agent = IntelliAgent(config)
    print()

    # Example queries
    queries = [
        "Explain quantum computing in simple terms",
        "What are the main applications of artificial intelligence?",
        "How does machine learning differ from deep learning?"
    ]

    print(f"Processing {len(queries)} example queries...\n")

    # Process queries
    for i, query in enumerate(queries, 1):
        print(f"\n{'#' * 80}")
        print(f"# Query {i}/{len(queries)}")
        print(f"{'#' * 80}")

        result = await agent.process_query(query)

        print(f"\n📝 RESPONSE:")
        print(f"{'-' * 80}")
        response_text = result['response']
        # Truncate long responses
        if len(response_text) > 500:
            print(f"{response_text[:500]}...")
        else:
            print(response_text)
        print(f"{'-' * 80}")
        print(f"Domain: {result['domain']}")
        print(f"Confidence: {result['confidence']:.2%}")
        print(f"Processing Time: {result['metadata']['processing_time']:.2f}s")

        # Add delay between queries to respect rate limits
        if i < len(queries):
            print("\nWaiting 2 seconds before next query...")
            await asyncio.sleep(2)

    # Show statistics
    print(f"\n{'=' * 80}")
    print("SYSTEM STATISTICS")
    print(f"{'=' * 80}")
    stats = agent.get_statistics()
    print(json.dumps(stats, indent=2))
    print(f"{'=' * 80}\n")

    print("✓ All queries processed successfully!")
    print("✓ IntelliAgent demonstration complete.\n")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n⚠ Interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Error: {e}")
        import traceback

        traceback.print_exc()