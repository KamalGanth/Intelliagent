import asyncio
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
from core.agent_base import BaseAgent, Task, AgentRole
from utils.llm_factory import get_llm_client


class ResearchAgent(BaseAgent):
    """
    Agent specialized in information gathering, source evaluation,
    and comprehensive research across domains.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, AgentRole.RESEARCH, config)
        self.search_history = []
        self.llm_client = get_llm_client()

    async def process(self, task: Task) -> Any:
        """Process research task with domain-aware retrieval"""

        query = task.description
        domain = task.metadata.get("domain")

        # Use Gemini to analyze and structure research
        research_prompt = f"""
        Conduct comprehensive research on the following query:

        Query: {query}
        Domain: {domain or "general"}

        Provide a structured JSON response with:
        {{
            "query": "{query}",
            "domain": "{domain}",
            "summary": "Comprehensive summary of research findings...",
            "key_findings": [
                "Finding 1 with explanation",
                "Finding 2 with explanation",
                "Finding 3 with explanation"
            ],
            "sources": [
                {{
                    "title": "Source Title",
                    "content": "Key information from source",
                    "credibility_score": 0.92,
                    "relevance_score": 0.88,
                    "source_type": "academic/documentation/article"
                }}
            ],
            "knowledge_graph_entities": [
                {{"entity": "Concept A", "relations": ["related_to", "causes"]}},
                {{"entity": "Concept B", "relations": ["implements", "extends"]}}
            ],
            "confidence": 0.87
        }}
        """

        system_instruction = f"You are a research expert specializing in {domain or 'general'} topics. Provide comprehensive, well-sourced information."

        research_results = await self.llm_client.generate_json(
            research_prompt,
            temperature=0.7,
            system_instruction=system_instruction
        )

        research_results["timestamp"] = datetime.now().isoformat()
        research_results["search_count"] = len(research_results.get("sources", []))

        self.search_history.append({
            "query": query,
            "results_count": research_results["search_count"],
            "timestamp": datetime.now()
        })

        return research_results

    def get_capabilities(self) -> List[str]:
        return [
            "information_retrieval",
            "source_evaluation",
            "domain_classification",
            "entity_extraction",
            "knowledge_synthesis"
        ]