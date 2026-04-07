"""Simple Neo4j connectivity diagnostic.

Run this from the project root with the virtualenv active.
It reads NEO4J_URI / NEO4J_USERNAME or NEO4J_USER and NEO4J_PASSWORD from the environment.
"""
import os
import sys
from dotenv import load_dotenv

load_dotenv()

NEO4J_URI = os.getenv("NEO4J_URI", "bolt://127.0.0.1:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", os.getenv("NEO4J_USER"))
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", os.getenv("NEO4J_PASS", os.getenv("NEO4J_PASSWORD")))

def main():
    try:
        from neo4j import GraphDatabase
    except Exception as e:
        print("neo4j driver not installed. Install with: pip install neo4j")
        sys.exit(1)

    if not NEO4J_USERNAME or not NEO4J_PASSWORD:
        print("NEO4J credentials not found in environment. Check your .env file.")
        sys.exit(1)

    print(f"Attempting connection to Neo4j at {NEO4J_URI} as {NEO4J_USERNAME}")

    try:
        driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USERNAME, NEO4J_PASSWORD))
        with driver.session() as session:
            # Test simple query
            node_count = session.run("MATCH (n) RETURN count(n) AS c").single().get('c')
            rel_count = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single().get('c')
            print("Connection successful.")
            print(f"Nodes: {node_count}    Relationships: {rel_count}")

            # Show up to 10 example nodes
            sample = session.run("MATCH (n) RETURN n LIMIT 10")
            print("\nSample nodes (up to 10):")
            for rec in sample:
                n = rec['n']
                props = dict(n.items())
                print(f"- label(s)={list(n.labels)} id={props.get('entity_id', props.get('name', '<no id>'))} props={props}")

        driver.close()
    except Exception as e:
        print("Failed to connect to Neo4j:\n", str(e))
        print("Common fixes:")
        print(" - Ensure Neo4j server is running (Neo4j Desktop or system service)")
        print(" - Ensure bolt port is reachable and credentials are correct")
        print(" - If Neo4j is managed by Desktop, add/connect to the same DB (see instructions)")
        sys.exit(2)

if __name__ == '__main__':
    main()
