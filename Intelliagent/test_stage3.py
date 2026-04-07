from agents.llm_contract import LLMKnowledge
from kg.models import Entity, Relation
from kg.kg_service import KnowledgeGraphService

fake_llm_output = {
    "entities": [
        {
            "name": "Neo4j",
            "type": "Technology",
            "description": "Graph database"
        },
        {
            "name": "Knowledge Graph",
            "type": "Concept",
            "description": "Graph-based knowledge representation"
        }
    ],
    "relations": [
        {
            "source": "Neo4j",
            "relation": "USES",
            "target": "Knowledge Graph",
            "confidence": 0.9
        }
    ]
}

knowledge = LLMKnowledge.model_validate(fake_llm_output)

entities = [Entity(**e.model_dump()) for e in knowledge.entities]
relations = [Relation(**r.model_dump()) for r in knowledge.relations]

kg = KnowledgeGraphService()
kg.add_llm_knowledge(entities, relations)
kg.close()

print("Stage 3 completed successfully")
