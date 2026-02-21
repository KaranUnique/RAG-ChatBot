import os
from typing import List, Dict, Any
import pypdf
from docx import Document
from config.settings import Config

class DocumentLoader:
    def __init__(self):
        self.supported_formats = Config.ALLOWED_EXTENSIONS
    
    def load_document(self, file_path: str) -> Dict[str, Any]:
        """Load a document and extract its text content."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")
        
        file_extension = os.path.splitext(file_path)[1].lower().lstrip('.')
        
        if file_extension not in self.supported_formats:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        if file_extension == 'pdf':
            content = self._load_pdf(file_path)
        elif file_extension == 'txt':
            content = self._load_txt(file_path)
        elif file_extension == 'docx':
            content = self._load_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_extension}")
        
        return {
            'file_path': file_path,
            'file_name': os.path.basename(file_path),
            'file_type': file_extension,
            'content': content,
            'metadata': {
                'file_size': os.path.getsize(file_path),
                'last_modified': os.path.getmtime(file_path)
            }
        }
    
    def _load_pdf(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = pypdf.PdfReader(file)
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
        except Exception as e:
            raise Exception(f"Error reading PDF file: {str(e)}")
        return text
    
    def _load_txt(self, file_path: str) -> str:
        """Extract text from TXT file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except Exception as e:
                raise Exception(f"Error reading TXT file: {str(e)}")
        except Exception as e:
            raise Exception(f"Error reading TXT file: {str(e)}")
    
    def _load_docx(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            raise Exception(f"Error reading DOCX file: {str(e)}")
    
    def batch_load(self, directory: str) -> List[Dict[str, Any]]:
        """Load all supported documents from a directory."""
        documents = []
        if not os.path.exists(directory):
            return documents
        
        for filename in os.listdir(directory):
            file_path = os.path.join(directory, filename)
            if os.path.isfile(file_path):
                file_extension = os.path.splitext(filename)[1].lower().lstrip('.')
                if file_extension in self.supported_formats:
                    try:
                        doc = self.load_document(file_path)
                        documents.append(doc)
                    except Exception as e:
                        print(f"Error loading {filename}: {str(e)}")
        
        return documents
