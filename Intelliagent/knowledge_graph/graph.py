from typing import List, Dict, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class RelationType(Enum):
    """Types of relationships in knowledge graph"""
    IS_A = "is_a"
    PART_OF = "part_of"
    CAUSES = "causes"
    RELATES_TO = "relates_to"
    IMPLEMENTS = "implements"
    REQUIRES = "requires"
    PRODUCES = "produces"
    CONTRADICTS = "contradicts"
    SUPPORTS = "supports"
    TEMPORAL = "temporal"


@dataclass
class Entity:
    """Knowledge graph entity/node"""
    entity_id: str
    name: str
    entity_type: str
    properties: Dict[str, Any] = field(default_factory=dict)
    embeddings: Optional[List[float]] = None
    confidence: float = 1.0
    created_at: datetime = field(default_factory=datetime.now)

    def __hash__(self):
        return hash(self.entity_id)

    def __eq__(self, other):
        return isinstance(other, Entity) and self.entity_id == other.entity_id


@dataclass
class Relation:
    """Knowledge graph relationship/edge"""
    relation_id: str
    source: Entity
    target: Entity
    relation_type: RelationType
    properties: Dict[str, Any] = field(default_factory=dict)
    confidence: float = 1.0
    bidirectional: bool = False
    created_at: datetime = field(default_factory=datetime.now)


@dataclass
class KnowledgePath:
    """Path through knowledge graph"""
    entities: List[Entity]
    relations: List[Relation]
    path_length: int
    confidence: float
    reasoning: str


class KnowledgeGraphBuilder:
    """
    Constructs knowledge graphs from text, structured data, and existing sources
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.entity_extraction_prompt = """
        Extract entities and their relationships from the following text.
        Identify:
        - Entities (concepts, people, places, things)
        - Relationships between entities
        - Entity properties and attributes

        Return as structured JSON.
        """

    async def extract_from_text(self, text: str, domain: Optional[str] = None) -> Tuple[List[Entity], List[Relation]]:
        """Extract entities and relations from text"""

        # Would use NLP/LLM to extract entities
        # Placeholder implementation
        entities = []
        relations = []

        # Example extractions
        entity1 = Entity(
            entity_id="e1",
            name="Machine Learning",
            entity_type="concept",
            properties={"domain": domain or "general"}
        )

        entity2 = Entity(
            entity_id="e2",
            name="Neural Networks",
            entity_type="concept",
            properties={"domain": domain or "general"}
        )

        relation = Relation(
            relation_id="r1",
            source=entity1,
            target=entity2,
            relation_type=RelationType.PART_OF,
            confidence=0.9
        )

        entities.extend([entity1, entity2])
        relations.append(relation)

        return entities, relations

    async def extract_from_documents(self, documents: List[Dict]) -> Tuple[List[Entity], List[Relation]]:
        """Extract knowledge from multiple documents"""
        all_entities = []
        all_relations = []

        for doc in documents:
            entities, relations = await self.extract_from_text(
                doc.get("content", ""),
                doc.get("domain")
            )
            all_entities.extend(entities)
            all_relations.extend(relations)

        # Deduplicate and merge entities
        unique_entities = self._deduplicate_entities(all_entities)

        return unique_entities, all_relations

    def _deduplicate_entities(self, entities: List[Entity]) -> List[Entity]:
        """Merge duplicate entities"""
        entity_map = {}

        for entity in entities:
            key = entity.name.lower()
            if key in entity_map:
                # Merge properties
                entity_map[key].properties.update(entity.properties)
                # Average confidence
                entity_map[key].confidence = (
                                                     entity_map[key].confidence + entity.confidence
                                             ) / 2
            else:
                entity_map[key] = entity

        return list(entity_map.values())


class KnowledgeGraph:
    """
    Main knowledge graph implementation with Neo4j persistence and in-memory fallback
    """

    def __init__(self, config: Dict[str, Any], neo4j_backend=None):
        self.config = config
        self.entities: Dict[str, Entity] = {}  # In-memory cache
        self.relations: List[Relation] = []
        self.adjacency: Dict[str, List[Relation]] = {}
        self.builder = KnowledgeGraphBuilder(config)
        
        # Neo4j backend (optional)
        self.backend = neo4j_backend
        self.use_neo4j = neo4j_backend is not None and neo4j_backend.driver is not None

    def add_entity(self, entity: Entity):
        """Add entity to graph (both in-memory and Neo4j if available)"""
        # In-memory storage
        self.entities[entity.entity_id] = entity
        if entity.entity_id not in self.adjacency:
            self.adjacency[entity.entity_id] = []
        
        # Persist to Neo4j
        if self.use_neo4j:
            self.backend.add_entity(
                entity.entity_id,
                entity.name,
                entity.entity_type,
                entity.properties
            )

    def add_relation(self, relation: Relation):
        """Add relation to graph"""
        # Ensure entities exist
        self.add_entity(relation.source)
        self.add_entity(relation.target)

        # In-memory storage
        self.relations.append(relation)
        self.adjacency[relation.source.entity_id].append(relation)

        if relation.bidirectional:
            reverse_relation = Relation(
                relation_id=f"{relation.relation_id}_rev",
                source=relation.target,
                target=relation.source,
                relation_type=relation.relation_type,
                properties=relation.properties,
                confidence=relation.confidence
            )
            self.adjacency[relation.target.entity_id].append(reverse_relation)
        
        # Persist to Neo4j
        if self.use_neo4j:
            self.backend.add_relation(
                relation.source.entity_id,
                relation.target.entity_id,
                relation.relation_type.value,
                relation.properties,
                relation.confidence
            )

    # (Removed duplicate no-neo4j methods)
    # The persistence-aware `add_entity` and `add_relation` implementations above
    # are the canonical ones and will handle both in-memory and Neo4j storage.

    async def build_from_documents(self, documents: List[Dict]):
        """Build graph from document collection"""
        entities, relations = await self.builder.extract_from_documents(documents)

        for entity in entities:
            self.add_entity(entity)

        for relation in relations:
            self.add_relation(relation)

    def find_entity(self, name: str) -> Optional[Entity]:
        """Find entity by name"""
        name_lower = name.lower()
        for entity in self.entities.values():
            if entity.name.lower() == name_lower:
                return entity
        return None

    def get_neighbors(self, entity: Entity,
                      relation_type: Optional[RelationType] = None) -> List[Entity]:
        """Get neighboring entities"""
        relations = self.adjacency.get(entity.entity_id, [])

        if relation_type:
            relations = [r for r in relations if r.relation_type == relation_type]

        return [r.target for r in relations]

    def find_path(self, start: Entity, end: Entity,
                  max_depth: int = 3) -> Optional[KnowledgePath]:
        """Find path between two entities using BFS"""
        if start == end:
            return KnowledgePath(
                entities=[start],
                relations=[],
                path_length=0,
                confidence=1.0,
                reasoning="Same entity"
            )

        visited = {start.entity_id}
        queue = [(start, [], [])]  # (entity, path_entities, path_relations)

        while queue:
            current, path_entities, path_relations = queue.pop(0)

            if len(path_entities) >= max_depth:
                continue

            for relation in self.adjacency.get(current.entity_id, []):
                neighbor = relation.target

                if neighbor.entity_id in visited:
                    continue

                new_path_entities = path_entities + [current]
                new_path_relations = path_relations + [relation]

                if neighbor == end:
                    # Found path
                    final_entities = new_path_entities + [neighbor]
                    confidence = self._compute_path_confidence(new_path_relations)

                    return KnowledgePath(
                        entities=final_entities,
                        relations=new_path_relations,
                        path_length=len(new_path_relations),
                        confidence=confidence,
                        reasoning=self._generate_path_reasoning(
                            final_entities, new_path_relations
                        )
                    )

                visited.add(neighbor.entity_id)
                queue.append((neighbor, new_path_entities, new_path_relations))

        return None

    def _compute_path_confidence(self, relations: List[Relation]) -> float:
        """Compute confidence of a path"""
        if not relations:
            return 1.0

        # Multiply confidences
        confidence = 1.0
        for relation in relations:
            confidence *= relation.confidence

        return confidence

    def _generate_path_reasoning(self, entities: List[Entity],
                                 relations: List[Relation]) -> str:
        """Generate natural language reasoning for path"""
        reasoning_parts = []

        for i, relation in enumerate(relations):
            source = entities[i]
            target = entities[i + 1]
            reasoning_parts.append(
                f"{source.name} {relation.relation_type.value} {target.name}"
            )

        return " -> ".join(reasoning_parts)

    def query_by_pattern(self, pattern: Dict[str, Any]) -> List[Dict]:
        """Query graph using pattern matching"""
        results = []

        # Simple pattern matching
        entity_type = pattern.get("entity_type")
        relation_type = pattern.get("relation_type")

        for entity in self.entities.values():
            if entity_type and entity.entity_type != entity_type:
                continue

            relations = self.adjacency.get(entity.entity_id, [])

            for relation in relations:
                if relation_type and relation.relation_type.value != relation_type:
                    continue

                results.append({
                    "source": entity,
                    "relation": relation,
                    "target": relation.target
                })

        return results

    def get_subgraph(self, entity: Entity, depth: int = 2) -> Dict[str, Any]:
        """Extract subgraph around entity"""
        subgraph_entities = set([entity])
        subgraph_relations = []

        queue = [(entity, 0)]
        visited = {entity.entity_id}

        while queue:
            current, current_depth = queue.pop(0)

            if current_depth >= depth:
                continue

            for relation in self.adjacency.get(current.entity_id, []):
                neighbor = relation.target
                subgraph_relations.append(relation)
                subgraph_entities.add(neighbor)

                if neighbor.entity_id not in visited:
                    visited.add(neighbor.entity_id)
                    queue.append((neighbor, current_depth + 1))

        return {
            "entities": list(subgraph_entities),
            "relations": subgraph_relations,
            "center": entity,
            "depth": depth
        }

    def infer_relations(self, entity1: Entity, entity2: Entity) -> List[Tuple[RelationType, float]]:
        """Infer possible relations between entities using graph reasoning"""
        inferred = []

        # Find paths between entities
        path = self.find_path(entity1, entity2, max_depth=2)

        if path:
            # Infer relation based on path
            if len(path.relations) == 2:
                r1, r2 = path.relations

                # Transitive inference rules
                if r1.relation_type == RelationType.IS_A and r2.relation_type == RelationType.IS_A:
                    inferred.append((RelationType.IS_A, path.confidence))
                elif r1.relation_type == RelationType.CAUSES and r2.relation_type == RelationType.CAUSES:
                    inferred.append((RelationType.CAUSES, path.confidence * 0.8))

        return inferred

    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        neo4j_stats = {}
        if self.use_neo4j and self.backend:
            neo4j_stats = self.backend.get_statistics()
        
        return {
            "entity_count": len(self.entities),
            "relation_count": len(self.relations),
            "entity_types": len(set(e.entity_type for e in self.entities.values())),
            "relation_types": len(set(r.relation_type for r in self.relations)),
            "avg_degree": len(self.relations) / len(self.entities) if self.entities else 0,
            "neo4j": neo4j_stats
        }

    def get_visualization_data(self, limit: int = 100) -> Dict[str, Any]:
        """Get graph data for visualization (nodes and links)"""
        nodes = []
        links = []
        
        # Use Neo4j if available, otherwise use in-memory
        if self.use_neo4j and self.backend:
            neo4j_nodes, neo4j_edges = self.backend.get_graph_data(limit=limit)
            
            # Convert Neo4j format to visualization format
            for node in neo4j_nodes[:limit]:
                nodes.append({
                    "id": node.get("entity_id", str(len(nodes))),
                    "label": node.get("name", "Unknown"),
                    "type": node.get("entity_type", "entity"),
                    "title": f"{node.get('name', 'Unknown')}\n({node.get('entity_type', 'entity')})"
                })
            
            for edge in neo4j_edges[:limit * 2]:
                links.append({
                    "source": edge.get("source"),
                    "target": edge.get("target"),
                    "label": edge.get("relation_type", "related"),
                    "strength": edge.get("confidence", 0.5)
                })
        else:
            # In-memory visualization
            entity_ids = list(self.entities.keys())[:limit]
            
            for eid in entity_ids:
                entity = self.entities[eid]
                nodes.append({
                    "id": entity.entity_id,
                    "label": entity.name,
                    "type": entity.entity_type,
                    "title": f"{entity.name}\n({entity.entity_type})",
                    "confidence": entity.confidence
                })
            
            entity_id_set = set(entity_ids)
            for relation in self.relations:
                if relation.source.entity_id in entity_id_set and relation.target.entity_id in entity_id_set:
                    links.append({
                        "source": relation.source.entity_id,
                        "target": relation.target.entity_id,
                        "label": relation.relation_type.value,
                        "strength": relation.confidence
                    })
        
        return {
            "nodes": nodes,
            "links": links,
            "statistics": self.get_statistics()
        }


class GraphReasoner:
    """
    Advanced reasoning over knowledge graphs
    """

    def __init__(self, graph: KnowledgeGraph):
        self.graph = graph

    async def answer_query(self, query: str) -> Dict[str, Any]:
        """Answer query using graph reasoning"""

        # Parse query to extract entities and intent
        # Simplified implementation

        result = {
            "query": query,
            "reasoning_type": "graph_traversal",
            "answer": None,
            "supporting_paths": [],
            "confidence": 0.0
        }

        # Extract key entities from query
        # Find relevant paths
        # Generate answer

        return result

    def detect_contradictions(self) -> List[Dict]:
        """Detect contradictory relations in graph"""
        contradictions = []

        for relation in self.graph.relations:
            if relation.relation_type == RelationType.CONTRADICTS:
                contradictions.append({
                    "entity1": relation.source,
                    "entity2": relation.target,
                    "confidence": relation.confidence
                })

        return contradictions


# Example usage
if __name__ == "__main__":
    config = {"max_depth": 3, "min_confidence": 0.6}

    kg = KnowledgeGraph(config)

    # Create sample entities
    ml = Entity("ml", "Machine Learning", "concept")
    nn = Entity("nn", "Neural Networks", "concept")
    ai = Entity("ai", "Artificial Intelligence", "concept")

    # Add entities
    kg.add_entity(ml)
    kg.add_entity(nn)
    kg.add_entity(ai)

    # Add relations
    kg.add_relation(Relation("r1", nn, ml, RelationType.PART_OF, confidence=0.95))
    kg.add_relation(Relation("r2", ml, ai, RelationType.PART_OF, confidence=0.9))

    # Find path
    path = kg.find_path(nn, ai)
    if path:
        print(f"Path found: {path.reasoning}")
        print(f"Confidence: {path.confidence}")

    print(f"\nGraph statistics: {kg.get_statistics()}")