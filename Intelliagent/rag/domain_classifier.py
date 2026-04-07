from typing import Tuple, Dict, Any
from enum import Enum

class Domain(Enum):
    """Supported domain categories"""
    SCIENCE = "science"
    MEDICAL = "medical"
    LEGAL = "legal"
    TECHNICAL = "technical"
    BUSINESS = "business"
    GENERAL = "general"

class DomainClassifier:
    """
    Classifies queries into domain categories for specialized retrieval
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.domain_keywords = {
            Domain.SCIENCE: ["experiment", "theory", "hypothesis", "research", "study"],
            Domain.MEDICAL: ["patient", "diagnosis", "treatment", "symptom", "medical"],
            Domain.LEGAL: ["law", "regulation", "contract", "liability", "court"],
            Domain.TECHNICAL: ["code", "implementation", "algorithm", "system", "architecture"],
            Domain.BUSINESS: ["revenue", "market", "strategy", "profit", "customer"],
        }

    async def classify(self, query: str) -> Tuple[Domain, float]:
        """
        Classify query into domain with confidence score
        """
        # Simple keyword-based classification (would use ML model in production)
        query_lower = query.lower()

        domain_scores = {}
        for domain, keywords in self.domain_keywords.items():
            score = sum(1 for keyword in keywords if keyword in query_lower)
            domain_scores[domain] = score / len(keywords)

        if not domain_scores or max(domain_scores.values()) < 0.1:
            return Domain.GENERAL, 1.0

        best_domain = max(domain_scores, key=domain_scores.get)
        confidence = domain_scores[best_domain]

        return best_domain, confidence

    def get_domain_config(self, domain: Domain) -> Dict[str, Any]:
        """Get domain-specific configuration"""
        configs = {
            Domain.SCIENCE: {
                "chunk_size": 768,
                "overlap": 100,
                "prioritize_citations": True,
                "temporal_weight": 0.8,
            },
            Domain.MEDICAL: {
                "chunk_size": 512,
                "overlap": 80,
                "require_credibility": True,
                "evidence_level_required": "high",
            },
            Domain.LEGAL: {
                "chunk_size": 1024,
                "overlap": 150,
                "preserve_context": True,
                "exact_match_weight": 0.9,
            },
            Domain.TECHNICAL: {
                "chunk_size": 512,
                "overlap": 50,
                "code_aware": True,
                "version_sensitive": True,
            },
            Domain.BUSINESS: {
                "chunk_size": 640,
                "overlap": 80,
                "temporal_weight": 0.9,
                "trend_aware": True,
            },
            Domain.GENERAL: {
                "chunk_size": 512,
                "overlap": 50,
            }
        }
        return configs.get(domain, configs[Domain.GENERAL])