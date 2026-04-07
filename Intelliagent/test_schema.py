from kg.models import Entity, Relation
from kg.validator import validate_entity, validate_relation

e = Entity(
    name="Neo4j",
    type="Technology",
    description="Graph database"
)

validate_entity(e)

validate_relation("Technology", "IMPLEMENTS")

print("Schema validation passed")
