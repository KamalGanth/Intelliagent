"""
Neo4j backend for Knowledge Graph persistence and queries
"""

from typing import List, Dict, Any, Optional, Tuple
from neo4j import GraphDatabase, Session
import logging

logger = logging.getLogger(__name__)


class Neo4jBackend:
    """Neo4j driver wrapper for knowledge graph operations"""

    def __init__(self, uri: str, username: str, password: str, database: str = "neo4j"):
        """Initialize Neo4j connection"""
        self.uri = uri
        self.username = username
        self.password = password
        self.database = database
        self.driver = None
        self.session = None

    def connect(self) -> bool:
        """Establish Neo4j connection"""
        try:
            self.driver = GraphDatabase.driver(
                self.uri,
                auth=(self.username, self.password),
                encrypted=False  # For local development
            )
            # Test connection
            with self.driver.session(database=self.database) as session:
                session.run("RETURN 1")
            logger.info(f"✓ Connected to Neo4j at {self.uri}")
            return True
        except Exception as e:
            logger.warning(f"⚠ Could not connect to Neo4j: {e}")
            logger.info("  Falling back to in-memory knowledge graph")
            return False

    def disconnect(self):
        """Close Neo4j connection"""
        if self.driver:
            self.driver.close()
            logger.info("Disconnected from Neo4j")

    def add_entity(self, entity_id: str, name: str, entity_type: str, 
                   properties: Dict[str, Any]) -> bool:
        """Add or update entity in Neo4j"""
        if not self.driver:
            return False

        try:
            with self.driver.session(database=self.database) as session:
                query = """
                MERGE (e:Entity {entity_id: $entity_id})
                SET e.name = $name, e.entity_type = $entity_type
                SET e += $properties
                RETURN e
                """
                session.run(query, 
                           entity_id=entity_id, 
                           name=name, 
                           entity_type=entity_type,
                           properties=properties)
            return True
        except Exception as e:
            logger.error(f"Error adding entity: {e}")
            return False

    def add_relation(self, source_id: str, target_id: str, relation_type: str,
                     properties: Dict[str, Any], confidence: float = 1.0) -> bool:
        """Add relationship between entities"""
        if not self.driver:
            return False

        try:
            with self.driver.session(database=self.database) as session:
                # Create relation based on type
                safe_type = relation_type.upper().replace("-", "_")
                query = f"""
                MATCH (s:Entity {{entity_id: $source_id}})
                MATCH (t:Entity {{entity_id: $target_id}})
                MERGE (s)-[r:{safe_type}]->(t)
                SET r.confidence = $confidence
                SET r += $properties
                RETURN r
                """
                session.run(query,
                           source_id=source_id,
                           target_id=target_id,
                           confidence=confidence,
                           properties=properties)
            return True
        except Exception as e:
            logger.error(f"Error adding relation: {e}")
            return False

    def get_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve entity from Neo4j"""
        if not self.driver:
            return None

        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(
                    "MATCH (e:Entity {entity_id: $entity_id}) RETURN e",
                    entity_id=entity_id
                )
                record = result.single()
                return dict(record["e"]) if record else None
        except Exception as e:
            logger.error(f"Error retrieving entity: {e}")
            return None

    def get_neighbors(self, entity_id: str, relation_type: Optional[str] = None) -> List[Dict]:
        """Get neighboring entities"""
        if not self.driver:
            return []

        try:
            with self.driver.session(database=self.database) as session:
                if relation_type:
                    safe_type = relation_type.upper().replace("-", "_")
                    query = f"""
                    MATCH (e:Entity {{entity_id: $entity_id}})-[:{safe_type}]->(n:Entity)
                    RETURN n, relationship
                    """
                else:
                    query = """
                    MATCH (e:Entity {entity_id: $entity_id})-[r]->(n:Entity)
                    RETURN n, r as relationship
                    """
                result = session.run(query, entity_id=entity_id)
                neighbors = []
                for record in result:
                    neighbor = dict(record["n"])
                    relationship = dict(record["relationship"])
                    neighbors.append({
                        "entity": neighbor,
                        "relation": relationship
                    })
                return neighbors
        except Exception as e:
            logger.error(f"Error retrieving neighbors: {e}")
            return []

    def get_graph_data(self, max_depth: int = 2, limit: int = 100) -> Tuple[List[Dict], List[Dict]]:
        """Retrieve entire graph data for visualization"""
        if not self.driver:
            return [], []

        try:
            with self.driver.session(database=self.database) as session:
                # Get nodes
                nodes_result = session.run(
                    f"MATCH (n:Entity) RETURN n LIMIT {limit}"
                )
                nodes = [dict(record["n"]) for record in nodes_result]

                # Get relationships
                edges_result = session.run(
                    f"""
                    MATCH (s:Entity)-[r]->(t:Entity) 
                    RETURN s.entity_id as source, t.entity_id as target, 
                           type(r) as relation_type, r.confidence as confidence
                    LIMIT {limit * 2}
                    """
                )
                edges = [dict(record) for record in edges_result]

                return nodes, edges
        except Exception as e:
            logger.error(f"Error retrieving graph data: {e}")
            return [], []

    def find_path(self, source_id: str, target_id: str, max_depth: int = 3) -> Optional[List[Dict]]:
        """Find shortest path between two entities"""
        if not self.driver:
            return None

        try:
            with self.driver.session(database=self.database) as session:
                query = """
                MATCH path = shortestPath(
                    (s:Entity {entity_id: $source_id})-[*0..%d]->(t:Entity {entity_id: $target_id})
                )
                RETURN path
                """ % max_depth
                result = session.run(query, source_id=source_id, target_id=target_id)
                record = result.single()
                if record:
                    path = record["path"]
                    # Convert path to list of nodes
                    return [{"id": node["entity_id"], "name": node["name"]} 
                           for node in path.nodes]
                return None
        except Exception as e:
            logger.error(f"Error finding path: {e}")
            return None

    def query_by_type(self, entity_type: str, limit: int = 50) -> List[Dict]:
        """Find all entities of a specific type"""
        if not self.driver:
            return []

        try:
            with self.driver.session(database=self.database) as session:
                result = session.run(
                    """
                    MATCH (e:Entity {entity_type: $entity_type})
                    RETURN e
                    LIMIT $limit
                    """,
                    entity_type=entity_type,
                    limit=limit
                )
                return [dict(record["e"]) for record in result]
        except Exception as e:
            logger.error(f"Error querying by type: {e}")
            return []

    def clear_graph(self) -> bool:
        """Delete all nodes and relationships (use with caution)"""
        if not self.driver:
            return False

        try:
            with self.driver.session(database=self.database) as session:
                session.run("MATCH (n) DETACH DELETE n")
                logger.warning("Knowledge graph cleared")
                return True
        except Exception as e:
            logger.error(f"Error clearing graph: {e}")
            return False

    def get_statistics(self) -> Dict[str, Any]:
        """Get graph statistics"""
        if not self.driver:
            return {"status": "disconnected"}

        try:
            with self.driver.session(database=self.database) as session:
                node_count = session.run("MATCH (n) RETURN count(n) as count")
                edge_count = session.run("MATCH ()--() RETURN count(*) as count")

                return {
                    "status": "connected",
                    "nodes": node_count.single()["count"],
                    "edges": edge_count.single()["count"]
                }
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {"status": "error", "message": str(e)}
