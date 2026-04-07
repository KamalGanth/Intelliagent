# kg/kg_service.py

from kg.neo4j_client import Neo4jClient
from kg.models import Entity, Relation
from kg.validator import validate_entity, validate_relation
from kg.models import Entity, Relation

class KnowledgeGraphService:
    def __init__(self):
        self.db = Neo4jClient()

    def add_entity(self, entity: Entity):
        validate_entity(entity)

        query = f"""
        MERGE (e:{entity.type} {{name: $name}})
        SET e.description = $description
        """
        self.db.run(
            query,
            {
                "name": entity.name,
                "description": entity.description
            }
        )

    def add_relation(self, src: Entity, relation: Relation, tgt: Entity):
        validate_relation(src.type, relation.relation)

        query = f"""
        MATCH (a:{src.type} {{name: $src_name}})
        MATCH (b:{tgt.type} {{name: $tgt_name}})
        MERGE (a)-[r:{relation.relation}]->(b)
        SET r.confidence = $confidence
        """
        self.db.run(
            query,
            {
                "src_name": src.name,
                "tgt_name": tgt.name,
                "confidence": relation.confidence
            }
        )

    def close(self):
        self.db.close()



    def add_llm_knowledge(self, entities, relations):
        entity_map = {}

        for e in entities:
            self.add_entity(e)
            entity_map[e.name] = e

        for r in relations:
            src = entity_map.get(r.source)
            tgt = entity_map.get(r.target)

            if src and tgt:
                self.add_relation(src, r, tgt)
