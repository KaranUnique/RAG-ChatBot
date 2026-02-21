import os
import json
from typing import List, Dict, Any, Optional
from sentence_transformers import SentenceTransformer
import chromadb
from chromadb.config import Settings
from config.settings import Config

class EmbeddingManager:
    def __init__(self, model_name: str = None, persist_directory: str = None):
        self.model_name = model_name or Config.EMBEDDING_MODEL
        self.persist_directory = persist_directory or Config.VECTOR_STORE_PATH
        self.model = SentenceTransformer(self.model_name)
        
        # Initialize ChromaDB
        os.makedirs(self.persist_directory, exist_ok=True)
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.collection = self.client.get_or_create_collection(name="documents")
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for a list of texts."""
        if not texts:
            return []
        
        embeddings = self.model.encode(texts, convert_to_tensor=False)
        return embeddings.tolist()
    
    def add_documents(self, chunks: List[Dict[str, Any]]) -> bool:
        """Add document chunks to the vector store."""
        if not chunks:
            return False
        
        try:
            texts = [chunk['content'] for chunk in chunks]
            embeddings = self.create_embeddings(texts)
            
            # Prepare data for ChromaDB
            ids = [f"doc_{i}_{chunk['metadata'].get('chunk_id', i)}" for i, chunk in enumerate(chunks)]
            metadatas = [chunk['metadata'] for chunk in chunks]
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            return True
        except Exception as e:
            print(f"Error adding documents to vector store: {str(e)}")
            return False
    
    def search_similar(self, query: str, n_results: int = None) -> List[Dict[str, Any]]:
        """Search for similar documents."""
        n_results = n_results or Config.MAX_RETRIEVED_DOCS
        
        try:
            query_embedding = self.create_embeddings([query])[0]
            
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] and results['metadatas'][0] else {},
                        'distance': results['distances'][0][i] if results['distances'] and results['distances'][0] else 0.0,
                        'id': results['ids'][0][i] if results['ids'] and results['ids'][0] else ''
                    })
            
            return formatted_results
        except Exception as e:
            print(f"Error searching similar documents: {str(e)}")
            return []
    
    def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the collection."""
        try:
            count = self.collection.count()
            return {
                'total_documents': count,
                'model_name': self.model_name,
                'persist_directory': self.persist_directory
            }
        except Exception as e:
            print(f"Error getting collection stats: {str(e)}")
            return {'total_documents': 0, 'error': str(e)}
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection."""
        try:
            self.client.delete_collection(name="documents")
            self.collection = self.client.get_or_create_collection(name="documents")
            return True
        except Exception as e:
            print(f"Error clearing collection: {str(e)}")
            return False
    
    def save_chunks_to_file(self, chunks: List[Dict[str, Any]], file_path: str) -> bool:
        """Save chunks to a JSON file."""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(chunks, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"Error saving chunks to file: {str(e)}")
            return False
    
    def load_chunks_from_file(self, file_path: str) -> List[Dict[str, Any]]:
        """Load chunks from a JSON file."""
        try:
            if not os.path.exists(file_path):
                return []
            
            with open(file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading chunks from file: {str(e)}")
            return []
