from kg.schema import NODE_TYPES, RELATION_TYPES
from kg.constraints import ALLOWED_RELATIONS

def validate_entity(entity):
    if entity.type not in NODE_TYPES:
        raise ValueError(f"Invalid node type: {entity.type}")

def validate_relation(src_type, relation):
    if relation not in RELATION_TYPES:
        raise ValueError(f"Invalid relation type: {relation}")

    if relation not in ALLOWED_RELATIONS.get(src_type, []):
        raise ValueError(
            f"Relation {relation} not allowed for node type {src_type}"
        )
