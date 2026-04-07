import asyncio
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
from core.agent_base import BaseAgent, Task, AgentRole
from utils.llm_factory import get_llm_client
from agents.llm_contract import LLMKnowledge

class ReasoningAgent(BaseAgent):
    """
    Agent specialized in logical reasoning, problem decomposition,
    and analytical thinking across multiple reasoning paradigms.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, AgentRole.REASONING, config)
        self.reasoning_strategies = [
            "deductive",
            "inductive",
            "abductive",
            "analogical",
            "causal"
        ]
        self.llm_client = get_llm_client()

    async def process(self, task: Task) -> Any:
        """Process reasoning task with multi-strategy approach"""

        query = task.metadata.get("query", "")
        context = task.result if hasattr(task, 'result') else {}

        # Use Gemini API for reasoning
        reasoning_prompt = f"""
        Analyze the following query using multiple reasoning strategies:

        Query: {query}
        Context: {json.dumps(context, indent=2)}

        Please provide a JSON response with:
        {{
            "reasoning_type": "multi-strategy",
            "analysis": {{
                "deductive": "If premises X and Y, then conclusion Z",
                "inductive": "Based on patterns observed...",
                "causal": "X causes Y because..."
            }},
            "conclusions": [
                {{"statement": "Conclusion 1", "confidence": 0.85}},
                {{"statement": "Conclusion 2", "confidence": 0.72}}
            ],
            "reasoning_chain": [
                "Step 1: Identify key components",
                "Step 2: Establish relationships",
                "Step 3: Apply logical rules",
                "Step 4: Validate conclusions"
            ],
            "assumptions": ["Assumption 1", "Assumption 2"]
        }}
        """

        system_instruction = "You are a logical reasoning expert. Analyze queries systematically using multiple reasoning strategies."

        result = await self.llm_client.generate_json(
            reasoning_prompt,
            temperature=0.7,
            system_instruction=system_instruction
        )

        result["timestamp"] = datetime.now().isoformat()
        return result

    def get_capabilities(self) -> List[str]:
        return [
            "logical_reasoning",
            "problem_decomposition",
            "causal_analysis",
            "hypothesis_generation",
            "argument_evaluation"
        ]
    
class ResearchAgent:
    async def extract_knowledge(self, query: str) -> LLMKnowledge:
        prompt = f"""
You are a research extraction agent.

Extract structured knowledge from the query.

Return STRICT JSON ONLY:

{{
  "entities": [
    {{
      "name": "...",
      "type": "Concept | Method | Technology | Paper | Dataset | Claim",
      "description": "optional"
    }}
  ],
  "relations": [
    {{
      "source": "...",
      "relation": "USES | IMPLEMENTS | SUPPORTS | RELATED_TO | CONTRADICTS",
      "target": "...",
      "confidence": 0.0-1.0
    }}
  ]
}}

Rules:
- No explanation
- No markdown
- Use only allowed types

Query:
{query}
"""

        client = get_llm_client()
        response = await client.generate_json(prompt)

        return LLMKnowledge.model_validate(response)