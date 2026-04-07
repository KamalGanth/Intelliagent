from pydantic import BaseModel
from typing import List, Optional

class LLMEntity(BaseModel):
    name: str
    type: str
    description: Optional[str] = None

class LLMRelation(BaseModel):
    source: str
    relation: str
    target: str
    confidence: Optional[float] = None

class LLMKnowledge(BaseModel):
    entities: List[LLMEntity]
    relations: List[LLMRelation]

