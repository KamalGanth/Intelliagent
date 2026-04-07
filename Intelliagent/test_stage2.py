from kg.kg_service import KnowledgeGraphService
from kg.models import Entity, Relation

kg = KnowledgeGraphService()

# Entities
concept = Entity(
    name="Retrieval Augmented Generation",
    type="Method",
    description="LLM technique using external knowledge"
)

technology = Entity(
    name="Neo4j",
    type="Technology",
    description="Graph database"
)

# Insert entities
kg.add_entity(concept)
kg.add_entity(technology)

# Relation
relation = Relation(
    source=concept.name,
    relation="USES",
    target=technology.name,
    confidence=0.95
)

kg.add_relation(concept, relation, technology)

kg.close()

print("Stage 2 test successful")
