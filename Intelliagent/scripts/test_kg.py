import asyncio
from main import IntelliAgent

config = {
    "model": {"model_name": "gemini-2.5-flash"},
    "knowledge_graph": {"max_depth":3, "min_confidence":0.6, "use_neo4j": False},
    "neo4j": {"uri":"bolt://localhost:7687","username":"neo4j","password":"password","database":"neo4j"}
}
agent = IntelliAgent(config)
kg = agent.knowledge_graph
from knowledge_graph.graph import Entity, Relation, RelationType

# Add sample entities
e1 = Entity(entity_id='t1', name='Test Concept A', entity_type='concept')
e2 = Entity(entity_id='t2', name='Test Concept B', entity_type='concept')
kg.add_entity(e1)
kg.add_entity(e2)
# Add relation
r = Relation(relation_id='r1', source=e1, target=e2, relation_type=RelationType.RELATES_TO, confidence=0.95)
kg.add_relation(r)

print('Entities:', len(kg.entities))
print('Relations:', len(kg.relations))
print('Visualization nodes:', kg.get_visualization_data(limit=10)['nodes'])
