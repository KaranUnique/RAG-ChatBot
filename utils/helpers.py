import os
import re
from typing import List, Dict, Any
import hashlib

def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing special characters."""
    # Remove or replace special characters
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = re.sub(r'\s+', '_', filename)
    return filename.strip()

def get_file_hash(file_path: str) -> str:
    """Generate MD5 hash of a file."""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception:
        return ""

def ensure_directory_exists(directory: str) -> bool:
    """Ensure directory exists, create if it doesn't."""
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception:
        return False

def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format."""
    if size_bytes == 0:
        return "0B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.1f}{size_names[i]}"

def clean_text(text: str) -> str:
    """Clean text by removing extra whitespace and normalizing."""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove non-printable characters except newlines
    text = re.sub(r'[^\x20-\x7E\n\r\t]', '', text)
    
    return text.strip()

def truncate_text(text: str, max_length: int = 100) -> str:
    """Truncate text to specified length with ellipsis."""
    if len(text) <= max_length:
        return text
    
    return text[:max_length - 3] + "..."

def extract_keywords(text: str, max_keywords: int = 10) -> List[str]:
    """Extract keywords from text using simple frequency analysis."""
    if not text:
        return []
    
    # Simple keyword extraction - remove common words and get frequent terms
    common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'me', 'him', 'her', 'us', 'them'}
    
    words = re.findall(r'\b\w+\b', text.lower())
    word_freq = {}
    
    for word in words:
        if len(word) > 2 and word not in common_words:
            word_freq[word] = word_freq.get(word, 0) + 1
    
    # Sort by frequency and return top keywords
    sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
    return [word for word, freq in sorted_words[:max_keywords]]

def validate_file_type(filename: str, allowed_types: List[str]) -> bool:
    """Validate if file type is allowed."""
    if not filename or '.' not in filename:
        return False
    
    extension = filename.split('.')[-1].lower()
    return extension in [ext.lower() for ext in allowed_types]

def create_backup(file_path: str, backup_suffix: str = '.backup') -> bool:
    """Create a backup of the specified file."""
    try:
        if os.path.exists(file_path):
            backup_path = file_path + backup_suffix
            with open(file_path, 'rb') as src, open(backup_path, 'wb') as dst:
                dst.write(src.read())
            return True
    except Exception:
        pass
    return False

def get_document_summary(text: str, max_sentences: int = 3) -> str:
    """Generate a simple summary by extracting the first few sentences."""
    if not text:
        return ""
    
    # Split into sentences (simple approach)
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    
    if len(sentences) <= max_sentences:
        return '. '.join(sentences) + ('.' if sentences else '')
    
    return '. '.join(sentences[:max_sentences]) + '.'

def merge_chunks(chunks: List[Dict[str, Any]], overlap_threshold: float = 0.8) -> List[Dict[str, Any]]:
    """Merge chunks that have high content overlap."""
    if not chunks:
        return []
    
    merged = []
    current_chunk = chunks[0].copy()
    
    for next_chunk in chunks[1:]:
        # Simple overlap detection based on common words
        current_words = set(current_chunk['content'].lower().split())
        next_words = set(next_chunk['content'].lower().split())
        
        if current_words and next_words:
            overlap = len(current_words & next_words) / len(current_words | next_words)
            
            if overlap > overlap_threshold:
                # Merge chunks
                current_chunk['content'] += ' ' + next_chunk['content']
                current_chunk['metadata']['chunk_size'] = len(current_chunk['content'])
            else:
                # Add current chunk and start new one
                merged.append(current_chunk)
                current_chunk = next_chunk.copy()
        else:
            merged.append(current_chunk)
            current_chunk = next_chunk.copy()
    
    merged.append(current_chunk)
    return merged
