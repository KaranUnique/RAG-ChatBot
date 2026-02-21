from typing import List, Dict, Any
from langchain.text_splitter import RecursiveCharacterTextSplitter
from config.settings import Config

class TextSplitter:
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
    
    def split_text(self, text: str, metadata: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """Split text into chunks with metadata."""
        if not text or not text.strip():
            return []
        
        chunks = self.splitter.split_text(text)
        
        result = []
        for i, chunk in enumerate(chunks):
            chunk_metadata = {
                'chunk_id': i,
                'chunk_size': len(chunk),
                'source': metadata.get('file_name', 'unknown') if metadata else 'unknown',
                'file_path': metadata.get('file_path', '') if metadata else '',
                'file_type': metadata.get('file_type', 'unknown') if metadata else 'unknown'
            }
            
            # Add any additional metadata
            if metadata:
                chunk_metadata.update({k: v for k, v in metadata.items() if k not in ['file_name', 'file_path', 'file_type']})
            
            result.append({
                'content': chunk,
                'metadata': chunk_metadata
            })
        
        return result
    
    def split_documents(self, documents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Split multiple documents into chunks."""
        all_chunks = []
        
        for doc in documents:
            chunks = self.split_text(doc['content'], doc.get('metadata', {}))
            all_chunks.extend(chunks)
        
        return all_chunks
    
    def get_chunk_statistics(self, chunks: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Get statistics about the chunks."""
        if not chunks:
            return {'total_chunks': 0}
        
        chunk_sizes = [len(chunk['content']) for chunk in chunks]
        
        return {
            'total_chunks': len(chunks),
            'min_chunk_size': min(chunk_sizes),
            'max_chunk_size': max(chunk_sizes),
            'avg_chunk_size': sum(chunk_sizes) / len(chunk_sizes),
            'total_characters': sum(chunk_sizes)
        }
