from kg.neo4j_client import Neo4jClient

db = Neo4jClient()

result = db.run("""
CREATE (n:FromPython {status: "Connected"})
RETURN n
""")

print("Success:", result)
db.close()
