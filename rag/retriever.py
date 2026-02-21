from typing import List, Dict, Any, Optional
from rag.embeddings import EmbeddingManager
from config.settings import Config

class DocumentRetriever:
    def __init__(self, embedding_manager: EmbeddingManager = None):
        self.embedding_manager = embedding_manager or EmbeddingManager()
        self.max_retrieved_docs = Config.MAX_RETRIEVED_DOCS
    
    def retrieve(self, query: str, n_results: int = None, score_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for a given query."""
        n_results = n_results or self.max_retrieved_docs
        
        # Search for similar documents
        results = self.embedding_manager.search_similar(query, n_results)
        
        # Filter by score threshold if provided
        if score_threshold > 0:
            results = [doc for doc in results if doc.get('distance', 1.0) <= (1.0 - score_threshold)]
        
        return results
    
    def retrieve_with_context(self, query: str, context_window: int = 2) -> List[Dict[str, Any]]:
        """Retrieve documents with additional context from adjacent chunks."""
        results = self.retrieve(query)
        
        # For now, return the basic results. In a more advanced implementation,
        # we could retrieve adjacent chunks from the same document
        return results
    
    def format_retrieved_docs(self, docs: List[Dict[str, Any]]) -> str:
        """Format retrieved documents for context."""
        if not docs:
            return "No relevant documents found."
        
        context = "Context from relevant documents:\n\n"
        for i, doc in enumerate(docs, 1):
            source = doc.get('metadata', {}).get('source', 'Unknown')
            content = doc.get('content', '')
            
            context += f"Document {i} (Source: {source}):\n"
            context += f"{content}\n\n"
        
        return context
    
    def get_retrieval_stats(self, query: str) -> Dict[str, Any]:
        """Get statistics about the retrieval process."""
        results = self.retrieve(query)
        
        return {
            'query': query,
            'num_retrieved': len(results),
            'sources': list(set([doc.get('metadata', {}).get('source', 'Unknown') for doc in results])),
            'avg_distance': sum([doc.get('distance', 0) for doc in results]) / len(results) if results else 0
        }
