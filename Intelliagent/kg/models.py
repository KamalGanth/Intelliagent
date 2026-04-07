from pydantic import BaseModel
from dataclasses import dataclass
from typing import Optional

class Entity(BaseModel):
    name: str
    type: str
    description: str | None = None

class Relation(BaseModel):
    source: str
    relation: str
    target: str
    confidence: float | None = None

@dataclass
class Entity:
    name: str
    type: str
    description: Optional[str] = None

@dataclass
class Relation:
    source: str
    relation: str
    target: str
    confidence: float = 0.8
