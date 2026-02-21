from typing import List, Dict, Any, Optional
from rag.retriever import DocumentRetriever
from rag.embeddings import EmbeddingManager
from llm.ollama_llm import OllamaLLM
from config.settings import Config

class RAGChain:
    def __init__(self, embedding_manager: EmbeddingManager = None, llm=None):
        self.embedding_manager = embedding_manager or EmbeddingManager()
        self.retriever = DocumentRetriever(self.embedding_manager)
        self.llm = llm or OllamaLLM()
        self.temperature = Config.TEMPERATURE
    
    def process_query(self, query: str, n_results: int = None) -> Dict[str, Any]:
        """Process a query using RAG pipeline."""
        try:
            # Retrieve relevant documents
            retrieved_docs = self.retriever.retrieve(query, n_results)
            
            # Format context
            context = self.retriever.format_retrieved_docs(retrieved_docs)
            
            # Generate response
            response = self._generate_response(query, context)
            
            return {
                'query': query,
                'response': response,
                'context': context,
                'sources': [doc.get('metadata', {}).get('source', 'Unknown') for doc in retrieved_docs],
                'num_retrieved_docs': len(retrieved_docs)
            }
        except Exception as e:
            return {
                'query': query,
                'response': f"Error processing query: {str(e)}",
                'context': "",
                'sources': [],
                'num_retrieved_docs': 0,
                'error': str(e)
            }
    
    def _generate_response(self, query: str, context: str) -> str:
        """Generate response using LLM with context."""
        prompt = f"""You are a helpful assistant that answers questions based on the provided context. 
Use only the information from the context to answer the question. If the context doesn't contain 
the answer, say "I don't have enough information to answer this question based on the provided documents."

Context:
{context}

Question: {query}

Answer:"""
        
        return self.llm.generate(prompt, temperature=self.temperature)
    
    def add_documents(self, chunks: List[Dict[str, Any]]) -> bool:
        """Add documents to the RAG system."""
        return self.embedding_manager.add_documents(chunks)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get statistics about the RAG system."""
        return self.embedding_manager.get_collection_stats()
    
    def clear_documents(self) -> bool:
        """Clear all documents from the RAG system."""
        return self.embedding_manager.clear_collection()
