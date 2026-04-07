from typing import List, Dict, Any, Optional
import numpy as np
from datetime import datetime
from rag.domain_classifier import Domain, DomainClassifier



class Document:
    """Document representation"""
    doc_id: str
    content: str
    metadata: Dict[str, Any]
    domain: Domain
    embedding: Optional[np.ndarray] = None
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

class RetrievalResult:
    """Result from retrieval operation"""
    documents: List[Document]
    scores: List[float]
    query: str
    domain: Optional[Domain]
    retrieval_strategy: str
    metadata: Dict[str, Any]

class DomainAwareRetriever:
    """
    Main RAG retriever with domain-specific strategies
    """

    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.classifier = DomainClassifier(config)
        self.embedder = EmbeddingEngine(config.get("embedding_model"))
        self.document_store: List[Document] = []
        self.domain_stores: Dict[Domain, List[Document]] = {
            domain: [] for domain in Domain
        }

    async def add_documents(self, documents: List[Document]):
        """Add documents to the store"""
        # Embed documents
        embeddings = await self.embedder.embed_documents(documents)

        for doc, embedding in zip(documents, embeddings):
            doc.embedding = embedding
            self.document_store.append(doc)
            self.domain_stores[doc.domain].append(doc)

    async def retrieve(self, query: str,
                       top_k: int = 5,
                       domain: Optional[Domain] = None,
                       filters: Optional[Dict] = None) -> RetrievalResult:
        """
        Retrieve relevant documents with domain-aware strategies
        """

        # Classify query if domain not specified
        if domain is None:
            domain, confidence = await self.classifier.classify(query)
        else:
            confidence = 1.0

        # Get domain-specific config
        domain_config = self.classifier.get_domain_config(domain)

        # Embed query
        query_embedding = await self.embedder.embed_text(query, domain)

        # Select retrieval strategy
        strategy = self._select_strategy(query, domain, domain_config)

        # Retrieve from appropriate store
        candidate_docs = self._get_candidates(domain, filters)

        if not candidate_docs:
            return RetrievalResult(
                documents=[],
                scores=[],
                query=query,
                domain=domain,
                retrieval_strategy=strategy,
                metadata={"message": "No documents found"}
            )

        # Compute similarities
        doc_embeddings = [doc.embedding for doc in candidate_docs]
        similarities = self.embedder.compute_similarity(query_embedding, doc_embeddings)

        # Apply domain-specific ranking
        ranked_scores = self._apply_domain_ranking(
            similarities, candidate_docs, domain, domain_config
        )

        # Select top-k
        top_indices = np.argsort(ranked_scores)[-top_k:][::-1]
        top_docs = [candidate_docs[i] for i in top_indices]
        top_scores = [ranked_scores[i] for i in top_indices]

        return RetrievalResult(
            documents=top_docs,
            scores=top_scores,
            query=query,
            domain=domain,
            retrieval_strategy=strategy,
            metadata={
                "domain_confidence": confidence,
                "candidates_evaluated": len(candidate_docs),
                "config_used": domain_config
            }
        )

    def _select_strategy(self, query: str, domain: Domain,
                         config: Dict) -> str:
        """Select optimal retrieval strategy based on query and domain"""

        if domain == Domain.LEGAL and config.get("exact_match_weight", 0) > 0.8:
            return "hybrid_exact_semantic"
        elif domain == Domain.MEDICAL and config.get("require_credibility"):
            return "credibility_weighted_semantic"
        elif domain == Domain.TECHNICAL and config.get("code_aware"):
            return "code_aware_semantic"
        else:
            return "semantic_similarity"

    def _get_candidates(self, domain: Domain,
                        filters: Optional[Dict]) -> List[Document]:
        """Get candidate documents for retrieval"""

        # Start with domain-specific store
        candidates = self.domain_stores.get(domain, []).copy()

        # If domain-specific store is small, add general documents
        if len(candidates) < 20:
            candidates.extend(self.domain_stores[Domain.GENERAL][:50])

        # Apply filters
        if filters:
            candidates = [
                doc for doc in candidates
                if all(
                    doc.metadata.get(k) == v
                    for k, v in filters.items()
                )
            ]

        return candidates

    def _apply_domain_ranking(self, similarities: List[float],
                              documents: List[Document],
                              domain: Domain,
                              config: Dict) -> List[float]:
        """Apply domain-specific ranking adjustments"""

        ranked_scores = similarities.copy()

        # Temporal weighting (recent docs get boost)
        if config.get("temporal_weight"):
            temporal_weight = config["temporal_weight"]
            now = datetime.now()
            for i, doc in enumerate(documents):
                age_days = (now - doc.timestamp).days
                recency_factor = np.exp(-age_days / 365) * temporal_weight
                ranked_scores[i] *= (1 + recency_factor)

        # Credibility weighting
        if config.get("require_credibility"):
            for i, doc in enumerate(documents):
                credibility = doc.metadata.get("credibility_score", 0.5)
                ranked_scores[i] *= credibility

        # Citation weighting
        if config.get("prioritize_citations"):
            for i, doc in enumerate(documents):
                citation_count = doc.metadata.get("citation_count", 0)
                citation_boost = min(citation_count / 100, 0.3)
                ranked_scores[i] *= (1 + citation_boost)

        return ranked_scores

    async def hybrid_search(self, query: str, top_k: int = 5) -> RetrievalResult:
        """
        Perform hybrid search combining semantic, keyword, and graph-based retrieval
        """
        # Get semantic results
        semantic_results = await self.retrieve(query, top_k=top_k * 2)

        # Would also perform:
        # - Keyword/BM25 search
        # - Knowledge graph traversal
        # - Re-ranking based on combined signals

        return semantic_results

class EmbeddingEngine:
    """
    Manages document embeddings with domain-aware strategies
    """

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.cache = {}

    async def embed_text(self, text: str, domain: Optional[Domain] = None) -> np.ndarray:
        """Generate embedding for text"""
        # Check cache
        cache_key = f"{text[:100]}_{domain}"
        if cache_key in self.cache:
            return self.cache[cache_key]

        # Simulate embedding (in production, use actual model)
        # Would use sentence-transformers or similar
        embedding = np.random.rand(384)  # Placeholder

        self.cache[cache_key] = embedding
        return embedding

    async def embed_documents(self, documents: List[Document]) -> List[np.ndarray]:
        """Batch embed documents"""
        embeddings = []
        for doc in documents:
            embedding = await self.embed_text(doc.content, doc.domain)
            embeddings.append(embedding)
        return embeddings

    def compute_similarity(self, query_embedding: np.ndarray,
                           doc_embeddings: List[np.ndarray]) -> List[float]:
        """Compute cosine similarity scores"""
        # Normalize embeddings
        query_norm = query_embedding / np.linalg.norm(query_embedding)

        similarities = []
        for doc_emb in doc_embeddings:
            doc_norm = doc_emb / np.linalg.norm(doc_emb)
            similarity = np.dot(query_norm, doc_norm)
            similarities.append(float(similarity))

        return similarities