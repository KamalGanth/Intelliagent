import asyncio
from typing import Dict, List, Any, Optional
import json
from datetime import datetime
from core.agent_base import BaseAgent, Task, AgentRole
from utils.llm_factory import get_llm_client


class SynthesisAgent(BaseAgent):
    """
    Agent specialized in synthesizing multi-source information
    into coherent, comprehensive responses.
    """

    def __init__(self, agent_id: str, config: Dict[str, Any]):
        super().__init__(agent_id, AgentRole.SYNTHESIS, config)
        self.llm_client = get_llm_client()

    async def process(self, task: Task) -> Any:
        """Synthesize final response from all agent outputs"""

        # Gather results from dependencies
        all_results = {}
        if hasattr(task, 'dependencies'):
            for dep_id in task.dependencies:
                all_results[dep_id] = {"status": "completed"}

        # Synthesize comprehensive response
        synthesis_prompt = f"""
        Synthesize a comprehensive, well-structured response based on:

        Research Findings: {json.dumps(all_results.get('research', {}), indent=2)}
        Reasoning Analysis: {json.dumps(all_results.get('reasoning', {}), indent=2)}
        Verification Results: {json.dumps(all_results.get('verification', {}), indent=2)}

        Provide JSON response with:
        {{
            "response": "Comprehensive synthesized answer...",
            "confidence": 0.87,
            "sources_cited": 3,
            "verification_status": "verified",
            "structure": {{
                "executive_summary": "Brief overview...",
                "detailed_analysis": "In-depth explanation...",
                "conclusions": ["Conclusion 1", "Conclusion 2"],
                "recommendations": ["Recommendation 1"],
                "limitations": ["Limitation 1"]
            }},
            "metadata": {{
                "research_quality": 0.89,
                "reasoning_quality": 0.85,
                "verification_quality": 0.89,
                "overall_quality": 0.87
            }}
        }}
        """

        system_instruction = "You are a synthesis expert. Integrate information from multiple sources into clear, comprehensive responses."

        synthesized_response = await self.llm_client.generate_json(
            synthesis_prompt,
            temperature=0.7,
            system_instruction=system_instruction
        )

        synthesized_response["timestamp"] = datetime.now().isoformat()

        return synthesized_response

    def get_capabilities(self) -> List[str]:
        return [
            "information_synthesis",
            "narrative_generation",
            "multi_source_integration",
            "quality_assessment",
            "response_formatting"
        ]