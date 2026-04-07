

ALLOWED_RELATIONS = {
    "Concept": ["RELATED_TO", "MENTIONED_IN"],
    "Method": ["USES", "EVALUATED_ON", "RELATED_TO"],
    "Technology": ["IMPLEMENTS", "USES"],
    "Paper": ["CITES", "PRODUCED_BY", "MENTIONED_IN"],
    "Claim": ["SUPPORTS", "CONTRADICTS"],
    "Dataset": ["RELATED_TO"],
    "Organization": ["PRODUCED_BY"],
    "Person": ["PRODUCED_BY"]
}
